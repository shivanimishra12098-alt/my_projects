"""Shared data loading and metrics used by the documentation and dashboard-preview scripts.
Every number that appears in the PDFs / PNGs is computed here from dataset/cleaned_data.csv."""
from pathlib import Path
import pandas as pd, numpy as np

ROOT  = Path(__file__).resolve().parent.parent
CLEAN = ROOT / 'dataset' / 'cleaned_data.csv'
RAW   = ROOT / 'dataset' / 'raw'
STAR  = ROOT / 'dataset' / 'star_schema'

NAVY, TEAL, ORANGE, RED, GREY, LIGHT = '#0B2545', '#13808B', '#F28C28', '#C8372D', '#6B7280', '#EEF3F6'

c = pd.read_csv(CLEAN, parse_dates=['date'])
last_date = c['date'].max()
first_date = c['date'].min()
last = c[c['date'] == last_date].copy()
n_countries, n_days = c['country_name'].nunique(), c['date'].nunique()

world = (c.groupby('date')[['confirmed','deaths','recovered','active','daily_new_cases','daily_new_deaths']].sum().reset_index())
world['new_cases_7d']  = world['daily_new_cases'].rolling(7).mean()
world['new_deaths_7d'] = world['daily_new_deaths'].rolling(7).mean()
W = world[world['date'] == last_date].iloc[0]

c['ym'] = c['date'].dt.strftime('%Y-%m')
monthly = (c.groupby('ym').agg(new_cases=('daily_new_cases','sum'), new_deaths=('daily_new_deaths','sum'), days=('date','nunique')).reset_index())
monthly['avg_daily_cases'] = monthly['new_cases'] / monthly['days']
monthly['deaths_per_100_new_cases'] = monthly['new_deaths'] * 100 / monthly['new_cases']
monthly['mom_pct'] = monthly['avg_daily_cases'].pct_change() * 100
days_in_month = pd.Series({ym: pd.Period(ym).days_in_month for ym in monthly['ym']})
monthly['coverage'] = np.where(monthly['days'] < monthly['ym'].map(days_in_month), 'Partial', 'Full')

region = (last.groupby('who_region').agg(countries=('country_name','count'), population=('population','sum'),
          confirmed=('confirmed','sum'), deaths=('deaths','sum'), recovered=('recovered','sum')).reset_index())
region['cfr'] = region['deaths'] * 100 / region['confirmed']
region['recovery'] = region['recovered'] * 100 / region['confirmed']
region['per_100k'] = region['confirmed'] * 1e5 / region['population']
region['share'] = region['confirmed'] * 100 / region['confirmed'].sum()
region = region.sort_values('confirmed', ascending=False).reset_index(drop=True)

top10 = last.nlargest(10, 'confirmed')[['country_name','confirmed','deaths']].copy()
top10['share'] = top10['confirmed'] * 100 / last['confirmed'].sum()
srt = last.sort_values(['confirmed','country_name'], ascending=[False, True])
cum = srt['confirmed'].cumsum() * 100 / srt['confirmed'].sum()
n_for_80 = int((cum < 80).sum() + 1)

cfr_top = last[last['confirmed'] >= 10000].nlargest(5, 'case_fatality_rate_pct')[['country_name','confirmed','deaths','case_fatality_rate_pct']]
per100k_top = last[last['population'] >= 1_000_000].nlargest(5, 'confirmed_per_100k')[['country_name','population','confirmed','confirmed_per_100k']]

# hotspots: last 14 days vs the 14 before
rec = c[c['date'] > last_date - pd.Timedelta(days=14)].groupby('country_name')['daily_new_cases'].sum()
prv = c[(c['date'] <= last_date - pd.Timedelta(days=14)) & (c['date'] > last_date - pd.Timedelta(days=28))].groupby('country_name')['daily_new_cases'].sum()
hot = pd.DataFrame({'prev14': prv, 'last14': rec}).dropna()
hot['change'] = hot['last14'] - hot['prev14']
hot['growth_pct'] = hot['change'] * 100 / hot['prev14'].where(hot['prev14'] > 0)
hot = hot[hot['prev14'] >= 1000].sort_values('growth_pct', ascending=False).reset_index()

# weekday pattern (day 1 is a baseline, so excluded)
wk = world[world['date'] > first_date].copy()
wk['dow'] = wk['date'].dt.dayofweek
weekday = wk.groupby('dow')[['daily_new_cases','daily_new_deaths']].mean().reset_index()
weekday['name'] = ['Mon','Tue','Wed','Thu','Fri','Sat','Sun']

# data-quality facts
neg_cases = c[c['daily_new_cases'] < 0]
neg_deaths_rows = int((c['daily_new_deaths'] < 0).sum())
neg_rec_rows = int((c['daily_new_recovered'] < 0).sum())
neg_active = c[c['active'] < 0][['date','country_name','confirmed','deaths','recovered','active']]
flag_rows = int(c['negative_correction_flag'].sum())
day_wise = pd.read_csv(RAW / 'day_wise.csv', parse_dates=['Date'])
dw = world.merge(day_wise, left_on='date', right_on='Date')
net_vs_source_days = int((dw['daily_new_cases'] != dw['New cases']).sum())
loc = pd.read_csv(STAR / 'dim_location.csv')
renamed = loc[loc['source_country_name'] != loc['country_name']][['source_country_name','country_name','iso3']]

def fmt(n, d=0):  return f'{n:,.{d}f}'
def pct(x, d=1):  return f'{x:.{d}f}%'
