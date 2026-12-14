"""Builds: documentation/er_diagram.png, screenshots/insight_*.png, powerbi/dashboard_preview.png"""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.ticker as mt
import graphviz
from common import *

SHOTS = ROOT / 'screenshots'; SHOTS.mkdir(exist_ok=True)
plt.rcParams.update({'font.family': 'DejaVu Sans', 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.titleweight': 'bold', 'axes.titlesize': 12, 'axes.labelcolor': GREY})
k_fmt = mt.FuncFormatter(lambda x, p: f'{x/1e6:.0f}M' if x >= 1e6 else (f'{x/1e3:.0f}K' if x >= 1e3 else f'{x:.0f}'))

# ---------------------------------------------------------------- ER diagram
def tbl(title, color, rows):
    h = f'<<TABLE BORDER="0" CELLBORDER="1" CELLSPACING="0" CELLPADDING="5">' \
        f'<TR><TD BGCOLOR="{color}" COLSPAN="3"><FONT COLOR="white" POINT-SIZE="15"><B>{title}</B></FONT></TD></TR>'
    for key, name, typ in rows:
        kc = {'PK': '#FDE9C9', 'FK': '#D8EEF0', 'PK, FK': '#FDE9C9'}.get(key, 'white')
        h += f'<TR><TD BGCOLOR="{kc}" ALIGN="LEFT"><FONT POINT-SIZE="11">{key or "&nbsp;&nbsp;"}</FONT></TD>' \
             f'<TD ALIGN="LEFT" PORT="{name.replace(' ', '_')}"><FONT POINT-SIZE="12">{name}</FONT></TD>' \
             f'<TD ALIGN="LEFT"><FONT POINT-SIZE="11" COLOR="#6B7280">{typ}</FONT></TD></TR>'
    return h + '</TABLE>>'

g = graphviz.Digraph('er', format='png', graph_attr={'rankdir': 'LR', 'dpi': '170', 'nodesep': '0.6', 'ranksep': '2.2',
        'label': '<<B>COVID-19 Disease Trend Analysis: star schema (Oracle)</B><BR/><FONT POINT-SIZE="11" COLOR="#6B7280">'
                 'Grain of the fact table: one country on one date  |  35,156 rows = 187 countries x 188 days (22 Jan to 27 Jul 2020)</FONT>>',
        'labelloc': 't', 'fontsize': '18', 'fontname': 'Helvetica', 'pad': '0.4'},
        node_attr={'shape': 'plain', 'fontname': 'Helvetica'}, edge_attr={'fontname': 'Helvetica'})
g.node('dim_date', tbl('DIM_DATE', NAVY, [('PK','date_id','NUMBER(8)  YYYYMMDD'),('','full_date','DATE (unique)'),('','year_num','NUMBER(4)'),
    ('','quarter_num','NUMBER(1)'),('','month_num','NUMBER(2)'),('','month_name','VARCHAR2(10)'),('','year_month','CHAR(7)'),
    ('','week_of_year','NUMBER(2)  ISO'),('','day_of_month','NUMBER(2)'),('','day_of_week','NUMBER(1)  1=Mon'),('','day_name','VARCHAR2(10)'),
    ('','is_weekend','NUMBER(1)'),('','day_number','NUMBER(4)')]))
g.node('fact', tbl('FACT_COVID_DAILY', TEAL, [('PK, FK','date_id','NUMBER(8)'),('PK, FK','location_id','NUMBER(4)'),
    ('','confirmed','NUMBER(12)  cumulative'),('','deaths','NUMBER(12)  cumulative'),('','recovered','NUMBER(12)  cumulative'),
    ('','active','NUMBER(12)  can be negative'),('','daily_new_cases','NUMBER(12)  net change'),('','daily_new_deaths','NUMBER(12)  net change'),
    ('','daily_new_recovered','NUMBER(12)  net change'),('','source_new_cases','NUMBER(12)  as in raw file'),
    ('','source_new_deaths','NUMBER(12)'),('','source_new_recovered','NUMBER(12)'),
    ('','negative_correction_flag','NUMBER(1)'),('','negative_active_flag','NUMBER(1)')]))
g.node('dim_location', tbl('DIM_LOCATION', NAVY, [('PK','location_id','NUMBER(4)'),('','country_name','VARCHAR2(60)  unique'),
    ('','source_country_name','VARCHAR2(60)'),('','iso3','CHAR(3)  unique'),('','continent','VARCHAR2(20)'),
    ('','who_region','VARCHAR2(30)'),('','population','NUMBER(12)'),('','latitude','NUMBER(9,4)'),('','longitude','NUMBER(9,4)')]))
g.node('stg', tbl('STG_COVID_CLEANED (staging)', GREY, [('','28 columns','1:1 copy of dataset/cleaned_data.csv'),
    ('','no constraints','loaded by SQL*Loader / SQL Developer')]))
ek = {'dir': 'both', 'arrowtail': 'teetee', 'arrowhead': 'crowodot', 'color': GREY, 'penwidth': '1.6', 'fontcolor': GREY, 'fontsize': '12'}
g.edge('dim_date:date_id:e', 'fact:date_id:w', label='  1 : many  ', **ek)
g.edge('dim_location:location_id:e', 'fact:location_id:w', label='  1 : many  ', **ek)
g.edge('stg', 'fact', label=' populates (load_data.sql)', style='dashed', color=ORANGE, fontcolor=ORANGE, constraint='false')
g.render(str(ROOT / 'documentation' / 'er_diagram'), cleanup=True)

# ---------------------------------------------------------------- insight charts
def save(fig, name): fig.savefig(SHOTS / name, dpi=150, bbox_inches='tight', facecolor='white'); plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 4.2))
ax.bar(world['date'], world['daily_new_cases'], color='#BFD9DD', width=1, label='Daily net new cases')
ax.plot(world['date'], world['new_cases_7d'], color=NAVY, lw=2.4, label='7-day average')
ax.yaxis.set_major_formatter(k_fmt); ax.set_title('World: daily new cases and 7-day average'); ax.legend(frameon=False, loc='upper left')
ax.annotate(f"{world['new_cases_7d'].iloc[-1]/1e3:,.0f}K / day\non {last_date:%d %b}", xy=(last_date, world['new_cases_7d'].iloc[-1]),
            xytext=(-95, -2), textcoords='offset points', fontsize=9, color=NAVY, arrowprops=dict(arrowstyle='-', color=NAVY))
save(fig, 'insight_world_daily_cases.png')

fig, ax = plt.subplots(figsize=(8, 4.4))
t = top10.iloc[::-1]
bars = ax.barh(t['country_name'], t['confirmed'], color=TEAL)
for b, s in zip(bars, t['share']): ax.text(b.get_width() + 4e4, b.get_y() + b.get_height()/2, f'{s:.1f}%', va='center', fontsize=9, color=GREY)
ax.xaxis.set_major_formatter(k_fmt); ax.set_title(f'Top 10 countries by confirmed cases ({last_date:%d %b %Y})'); ax.set_xlim(0, t['confirmed'].max()*1.15)
save(fig, 'insight_top10_countries.png')

fig, ax1 = plt.subplots(figsize=(9, 4.2)); x = np.arange(len(monthly)); lab = [f"{m[5:]}/{m[2:4]}" + ('*' if cv == 'Partial' else '') for m, cv in zip(monthly['ym'], monthly['coverage'])]
ax1.bar(x, monthly['avg_daily_cases'], color=TEAL, width=0.6, label='Avg daily new cases')
ax1.set_xticks(x); ax1.set_xticklabels(lab); ax1.yaxis.set_major_formatter(k_fmt); ax1.set_ylabel('Avg daily new cases')
ax2 = ax1.twinx(); ax2.spines['right'].set_visible(True); ax2.plot(x, monthly['deaths_per_100_new_cases'], color=ORANGE, marker='o', lw=2.2, label='Deaths per 100 new cases')
ax2.set_ylabel('New deaths per 100 new cases'); ax1.set_title('Since April: cases kept rising while deaths per new case fell')
fig.text(0.01, -0.02, '* partial month (data starts 22 Jan, ends 27 Jul 2020)', fontsize=8, color=GREY)
save(fig, 'insight_monthly_trend.png')

fig, ax = plt.subplots(figsize=(8, 3.8)); r = region.iloc[::-1]
ax.barh(r['who_region'], r['share'], color=TEAL)
for i, (s, cf) in enumerate(zip(r['share'], r['cfr'])): ax.text(s + 0.8, i, f'{s:.1f}% of cases  |  CFR {cf:.1f}%', va='center', fontsize=9, color=GREY)
ax.set_xlim(0, 85); ax.set_xlabel('Share of world confirmed cases (%)'); ax.set_title('WHO regions: share of cases and case fatality rate (CFR)')
save(fig, 'insight_who_regions.png')

fig, ax = plt.subplots(figsize=(8, 4.2)); h = hot.head(10).iloc[::-1]
ax.barh(h['country_name'], h['growth_pct'], color=ORANGE)
for i, (g_, a, b) in enumerate(zip(h['growth_pct'], h['prev14'], h['last14'])): ax.text(g_ + 4, i, f'{a:,.0f} to {b:,.0f}', va='center', fontsize=8.5, color=GREY)
ax.set_xlim(0, h['growth_pct'].max()*1.35); ax.set_xlabel('Change in new cases, last 14 days vs the 14 days before (%)')
ax.set_title('Hotspots: fastest-growing countries (at least 1,000 cases in the earlier window)')
save(fig, 'insight_hotspots.png')

fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.6))
a1.bar(weekday['name'], weekday['daily_new_cases'], color=TEAL); a1.yaxis.set_major_formatter(k_fmt); a1.set_title('Avg world new cases by weekday')
a2.bar(weekday['name'], weekday['daily_new_deaths'], color=ORANGE); a2.yaxis.set_major_formatter(mt.FuncFormatter(lambda x, p: f'{x:,.0f}')); a2.set_title('Avg world new deaths by weekday')
fig.tight_layout(); save(fig, 'insight_weekday_pattern.png')

# ---------------------------------------------------------------- dashboard preview (design reference for the Power BI build)
fig = plt.figure(figsize=(16, 9.2), facecolor='#F4F6F8')
fig.add_artist(plt.Rectangle((0, 0.93), 1, 0.07, transform=fig.transFigure, color=NAVY))
fig.text(0.02, 0.955, 'COVID-19 Disease Trend Analysis', color='white', fontsize=19, fontweight='bold', va='center')
fig.text(0.98, 0.955, f'Data as of {last_date:%d %b %Y}  |  187 countries', color='#BFD9DD', fontsize=11, ha='right', va='center')
tiles = [('Confirmed', fmt(W['confirmed']), NAVY), ('Deaths', fmt(W['deaths']), RED), ('Recovered', fmt(W['recovered']), TEAL),
         ('Active', fmt(W['active']), ORANGE), ('Case fatality rate', pct(W['deaths']*100/W['confirmed'], 2), GREY),
         ('7-day avg new cases', fmt(W['new_cases_7d']), NAVY)]
for i, (lab_, val, col) in enumerate(tiles):
    ax = fig.add_axes([0.02 + i*0.1625, 0.80, 0.155, 0.105]); ax.set_facecolor('white'); ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values(): s.set_color('#DDE3E8')
    ax.add_patch(plt.Rectangle((0, 0), 0.025, 1, color=col, transform=ax.transAxes))
    ax.text(0.09, 0.66, lab_, fontsize=10, color=GREY, transform=ax.transAxes); ax.text(0.09, 0.2, val, fontsize=18, fontweight='bold', color=col, transform=ax.transAxes)
def panel(rect, title):
    ax = fig.add_axes(rect); ax.set_facecolor('white'); ax.set_title(title, loc='left', fontsize=11, color=NAVY, pad=8)
    for s in ('top', 'right'): ax.spines[s].set_visible(False)
    return ax
ax = panel([0.04, 0.42, 0.40, 0.31], 'Daily new cases and 7-day average')
ax.bar(world['date'], world['daily_new_cases'], color='#BFD9DD', width=1); ax.plot(world['date'], world['new_cases_7d'], color=NAVY, lw=2); ax.yaxis.set_major_formatter(k_fmt)
ax = panel([0.52, 0.42, 0.20, 0.31], 'Top 10 countries: confirmed')
t = top10.iloc[::-1]; ax.barh(t['country_name'], t['confirmed'], color=TEAL); ax.xaxis.set_major_formatter(k_fmt); ax.tick_params(labelsize=8)
ax = panel([0.80, 0.42, 0.18, 0.31], 'Share of cases by WHO region')
rr = region.iloc[::-1]; ax.barh(rr['who_region'], rr['share'], color=ORANGE); ax.tick_params(labelsize=8)
ax = panel([0.04, 0.06, 0.40, 0.28], 'Map: confirmed cases (bubble = size)')
ax.scatter(last['longitude'], last['latitude'], s=last['confirmed']/last['confirmed'].max()*900 + 6, color=TEAL, alpha=0.45, edgecolor=NAVY, linewidth=0.4)
ax.set_xlim(-180, 180); ax.set_ylim(-60, 80); ax.set_xticks([]); ax.set_yticks([])
ax = panel([0.52, 0.06, 0.20, 0.28], 'Avg daily new cases by month')
ax.bar([m[5:] for m in monthly['ym']], monthly['avg_daily_cases'], color=TEAL); ax.yaxis.set_major_formatter(k_fmt); ax.tick_params(labelsize=8)
ax = panel([0.80, 0.06, 0.18, 0.28], 'Hotspots: growth, last 14 days (%)')
h = hot.head(6).iloc[::-1]; ax.barh(h['country_name'], h['growth_pct'], color=RED); ax.tick_params(labelsize=8)
fig.text(0.5, 0.012, 'Design reference rendered with Python from cleaned_data.csv. The interactive Power BI version is built from powerbi/README_powerbi.md.', ha='center', fontsize=8.5, color=GREY)
fig.savefig(ROOT / 'powerbi' / 'dashboard_preview.png', dpi=110, facecolor=fig.get_facecolor()); plt.close(fig)
print('figures done')
