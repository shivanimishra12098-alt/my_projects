"""Builds documentation/problem_statement.pdf, data_quality_report.pdf and insights.pdf (reportlab)."""
import matplotlib, os
from PIL import Image as PILImage
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle,
                                Image, PageBreak, KeepTogether)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from common import *

fd = os.path.join(matplotlib.get_data_path(), 'fonts', 'ttf')
pdfmetrics.registerFont(TTFont('DV', os.path.join(fd, 'DejaVuSans.ttf')))
pdfmetrics.registerFont(TTFont('DV-B', os.path.join(fd, 'DejaVuSans-Bold.ttf')))
pdfmetrics.registerFont(TTFont('DV-I', os.path.join(fd, 'DejaVuSans-Oblique.ttf')))
pdfmetrics.registerFontFamily('DV', normal='DV', bold='DV-B', italic='DV-I', boldItalic='DV-B')

cNAVY, cTEAL, cORANGE, cGREY, cLIGHT = map(colors.HexColor, [NAVY, TEAL, ORANGE, GREY, LIGHT])
S = {
 'title': ParagraphStyle('title', fontName='DV-B', fontSize=21, leading=26, textColor=cNAVY, spaceAfter=4),
 'sub':   ParagraphStyle('sub',   fontName='DV',   fontSize=10.5, leading=14, textColor=cGREY, spaceAfter=10),
 'h1':    ParagraphStyle('h1',    fontName='DV-B', fontSize=13.5, leading=17, textColor=cNAVY, spaceBefore=14, spaceAfter=6, keepWithNext=1),
 'h2':    ParagraphStyle('h2',    fontName='DV-B', fontSize=11, leading=14, textColor=cTEAL, spaceBefore=8, spaceAfter=3, keepWithNext=1),
 'body':  ParagraphStyle('body',  fontName='DV',   fontSize=9.4, leading=13.6, spaceAfter=5),
 'bul':   ParagraphStyle('bul',   fontName='DV',   fontSize=9.4, leading=13.4, leftIndent=13, bulletIndent=2, spaceAfter=2.5),
 'cell':  ParagraphStyle('cell',  fontName='DV',   fontSize=8.2, leading=10.6),
 'cellb': ParagraphStyle('cellb', fontName='DV-B', fontSize=8.2, leading=10.6, textColor=colors.white),
 'note':  ParagraphStyle('note',  fontName='DV-I', fontSize=8.2, leading=11, textColor=cGREY, spaceAfter=6),
 'call':  ParagraphStyle('call',  fontName='DV',   fontSize=9.4, leading=13.4, textColor=cNAVY),
}
P = lambda t, s='body': Paragraph(t, S[s])
def bullets(items): return [Paragraph(t, S['bul'], bulletText='•') for t in items]

def table(rows, widths, header=True, align_right=()):
    data = []
    for i, r in enumerate(rows):
        data.append([Paragraph(str(x), S['cellb'] if (header and i == 0) else S['cell']) for x in r])
    t = Table(data, colWidths=[w*cm for w in widths], repeatRows=1 if header else 0)
    st = [('VALIGN', (0,0), (-1,-1), 'TOP'), ('GRID', (0,0), (-1,-1), 0.4, colors.HexColor('#D5DCE2')),
          ('TOPPADDING', (0,0), (-1,-1), 3.5), ('BOTTOMPADDING', (0,0), (-1,-1), 3.5), ('LEFTPADDING', (0,0), (-1,-1), 5), ('RIGHTPADDING', (0,0), (-1,-1), 5)]
    if header: st += [('BACKGROUND', (0,0), (-1,0), cNAVY)]
    for i in range(1 if header else 0, len(rows)):
        if i % 2 == 0: st.append(('BACKGROUND', (0,i), (-1,i), cLIGHT))
    t.setStyle(TableStyle(st)); return t

def callout(text):
    t = Table([[Paragraph(text, S['call'])]], colWidths=[17*cm])
    t.setStyle(TableStyle([('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#E6F2F3')), ('LINEBEFORE', (0,0), (0,-1), 3, cTEAL),
                           ('LEFTPADDING', (0,0), (-1,-1), 10), ('RIGHTPADDING', (0,0), (-1,-1), 10), ('TOPPADDING', (0,0), (-1,-1), 7), ('BOTTOMPADDING', (0,0), (-1,-1), 7)]))
    return t

def img(path, width_cm):
    w, h = PILImage.open(path).size
    return Image(str(path), width=width_cm*cm, height=width_cm*cm*h/w)

def build(path, title, story):
    def deco(canv, doc):
        canv.saveState(); canv.setFont('DV', 7.5); canv.setFillColor(cGREY)
        canv.drawString(2*cm, 1.2*cm, f'COVID-19 Disease Trend Analysis  |  {title}')
        canv.drawRightString(A4[0]-2*cm, 1.2*cm, f'Page {doc.page}')
        canv.setStrokeColor(colors.HexColor('#D5DCE2')); canv.line(2*cm, 1.55*cm, A4[0]-2*cm, 1.55*cm); canv.restoreState()
    doc = BaseDocTemplate(str(path), pagesize=A4, leftMargin=2*cm, rightMargin=2*cm, topMargin=1.8*cm, bottomMargin=2.1*cm, title=title, author='COVID-19 Disease Trend Analysis project')
    doc.addPageTemplates([PageTemplate(id='p', frames=[Frame(2*cm, 2.1*cm, A4[0]-4*cm, A4[1]-3.9*cm, id='f', leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)], onPage=deco)])
    doc.build(story)

DOC = ROOT / 'documentation'; SH = ROOT / 'screenshots'
cc = pd.read_csv(RAW / 'covid_19_clean_complete.csv')
period = f'{first_date:%d %b %Y} to {last_date:%d %b %Y}'

# ====================================================================== 1. PROBLEM STATEMENT
s = [P('Problem Statement', 'title'), P(f'COVID-19 Disease Trend Analysis Using Python, Oracle SQL and Power BI', 'sub')]
s.append(table([['Item', 'Detail'],
    ['Project', 'COVID-19 Disease Trend Analysis'],
    ['Data window', f'{period} ({n_days} days)'],
    ['Coverage', f'{n_countries} countries / regions, six WHO regions'],
    ['Tools', 'Python (pandas, Jupyter), Oracle SQL, Power BI'],
    ['Primary dataset', 'full_grouped.csv (one row per country per day, {} rows)'.format(fmt(len(c)))]], [3.6, 13.4]))
s += [P('1. Background', 'h1'),
      P('COVID-19 spread unevenly across countries and over time. Public health teams, planners and the public needed to know where the burden was highest, '
        'how fast it was growing and how severe it was. Daily case reports are published as large cumulative tables, one row per country per day. '
        'In that raw form they are hard to read, they contain reporting corrections, and they do not carry the reference data (population, ISO codes) that fair comparisons need.'),
      P('2. Problem statement', 'h1'),
      callout('<b>How can raw, cumulative, country-level COVID-19 reports be turned into a trustworthy, queryable and visual analytics solution that shows where the '
              'disease burden is concentrated, how it evolved over time, how severe it is relative to population, and where it is accelerating, while being open about data quality limits?</b>'),
      P('3. Objectives', 'h1')]
s += bullets(['<b>Explore</b> the raw files and document their structure, quality and limits (Phase 1, <i>data_exploration.ipynb</i>).',
              '<b>Clean and enrich</b> the data with Python: standardise names, add ISO3, continent, population and coordinates, handle negative corrections, derive rates and rolling averages (Phase 2, <i>data_cleaning.ipynb</i>).',
              '<b>Model and store</b> the data in an Oracle star schema (two dimensions, one fact) and expose reusable views (Phase 3, <i>sql/</i>).',
              '<b>Answer</b> ten business questions with documented SQL (16 queries).',
              '<b>Visualise</b> results in a four-page Power BI dashboard (Phase 4, <i>powerbi/</i>).',
              '<b>Document</b> the data quality and the insights so every number can be traced to its source (Phase 5, <i>documentation/</i>).'])
s.append(P('4. Business questions', 'h1'))
s.append(table([['#', 'Business question', 'SQL query', 'Dashboard page'],
    ['1', 'What are the world totals on the latest day?', 'Q1', 'Overview'],
    ['2', 'Which countries carry most cases, and how concentrated is the burden?', 'Q2, Q3', 'Overview'],
    ['3', 'How severe (case fatality rate) and how intense (cases per 100,000 people) is it by country?', 'Q4, Q5', 'Country Explorer'],
    ['4', 'How do WHO regions and continents compare?', 'Q6, Q7', 'Overview'],
    ['5', 'How did new cases and deaths change month by month and week by week?', 'Q8, Q9, Q10', 'Trends'],
    ['6', 'Is there a weekday reporting rhythm that distorts daily numbers?', 'Q11', 'Trends'],
    ['7', 'Which countries led the world at each stage?', 'Q12', 'Trends'],
    ['8', 'How fast did countries escalate, and when was each country\'s worst day?', 'Q13, Q14', 'Country Explorer'],
    ['9', 'Where are new cases rising fastest right now?', 'Q15', 'Trends / Overview'],
    ['10', 'How reliable is the data, and where are the corrections?', 'Q16', 'Data Quality']], [0.9, 9.6, 2.5, 4.0]))
s += [P('5. Scope', 'h1'), P('<b>In scope</b>', 'h2')]
s += bullets(['Country-level daily cumulative confirmed cases, deaths, recovered and active cases.',
              'Derived measures: net daily change, 7-day averages, case fatality rate, recovery rate, cases per 100,000 people, days since first case.',
              'Month, week and weekday trends; regional and continental comparison; hotspot detection; data quality audit.'])
s.append(P('<b>Out of scope</b>', 'h2'))
s += bullets(['Forecasting, causal explanations, testing volumes, vaccination, age structure, hospital capacity (none is in the dataset).',
              'Province or county detail (only used to derive country coordinates).',
              f'Anything after {last_date:%d %b %Y}: the data ends there, so findings describe the first seven months of 2020 only.'])
s += [P('6. Data sources', 'h1'),
      table([['File', 'One row means', 'Rows', 'Role in this project'],
             ['full_grouped.csv', 'one country on one date', fmt(len(c)), 'Primary dataset (copied to dataset/raw_data.csv)'],
             ['covid_19_clean_complete.csv', 'one province or country on one date', fmt(len(cc)), 'Latitude / longitude; used to validate totals'],
             ['day_wise.csv', 'the whole world on one date', fmt(len(day_wise)), 'Used only to validate world totals'],
             ['GeoNames reference (geonamescache package)', 'one country', '187 matched', 'ISO3 code, continent, population']], [4.6, 4.6, 1.8, 6.0]),
      P('The three COVID files describe the same data at different levels and agree exactly, so they are never stacked together (that would count cases two or three times).', 'note'),
      P('7. Approach', 'h1'),
      table([['Phase', 'What happens', 'Output'],
             ['1  Explore', 'Profile structure, missing values, duplicates, date coverage, names, negatives', 'data_exploration.ipynb'],
             ['2  Clean (Python)', 'Standardise, enrich, flag, derive, validate against the other files', 'cleaned_data.csv, star_schema/*.csv, data_cleaning.ipynb'],
             ['3  Store and analyse (Oracle SQL)', 'Staging table, star schema, 8 views, 16 analysis queries', 'sql/*.sql'],
             ['4  Visualise (Power BI)', 'Star-schema model, DAX measures, four report pages', 'powerbi/ build kit and preview'],
             ['5  Document', 'ER diagram, data quality report, insights, README', 'documentation/, README.md']], [4.2, 8.0, 4.8]),
      P('8. Success criteria', 'h1')]
s += bullets(['Cleaned world totals equal the <i>day_wise.csv</i> totals on all 188 days (Confirmed, Deaths, Recovered, Active): <b>met, 0 mismatches</b>.',
              'Country totals equal <i>covid_19_clean_complete.csv</i> on every country-day: <b>met, 0 mismatches</b>.',
              'Every one of the 35,156 rows has an ISO3 code and a population: <b>met</b>.',
              'SQL views and queries return the same figures as an independent pandas calculation: <b>met</b> (see README, section Verification).',
              'Every limitation that changes how a number should be read is stated in the data quality report and the insights.'])
s += [P('9. Key assumptions and limitations', 'h1')]
s += bullets(['Confirmed cases depend on how much each country tested, so case counts and rates are not directly comparable between countries.',
              'Populations are a fixed reference snapshot, so per-100,000 values compare countries roughly rather than officially.',
              'There is no reporting-date information, so reporting delays cannot be measured.',
              'January (from the 22nd) and July (to the 27th) are partial months; month comparisons use daily averages.'])
build(DOC / 'problem_statement.pdf', 'Problem Statement', s)

# ====================================================================== 2. DATA QUALITY REPORT
prov = cc.dropna(subset=['Province/State']).groupby('Country/Region')['Province/State'].nunique()
multi = ', '.join(prov[prov > 1].index)
corr_by_country = (c[c['negative_correction_flag'] == 1].groupby('country_name').size().sort_values(ascending=False).head(8))
neg_cases_tot = int(neg_cases['daily_new_cases'].sum())
worst = neg_cases.nsmallest(3, 'daily_new_cases')
s = [P('Data Quality Report', 'title'), P(f'Assessment of full_grouped.csv and the cleaned output  |  {period}  |  {fmt(len(c))} rows, {n_countries} countries', 'sub')]
s.append(callout(f'<b>Summary.</b> The raw file is structurally sound (complete country-by-day grid, no missing values, no duplicates, totals agree exactly with the two other files). '
                 f'The real issues are <b>reporting corrections</b> that the source hides ({len(neg_cases)} country-days where cases were revised down, {fmt(abs(neg_cases_tot))} cases in total), '
                 f'<b>2 negative Active values</b>, <b>inconsistent country names</b> and <b>missing reference data</b> (ISO codes, population). All were handled in Python and are flagged in the data, not silently changed.'))
s += [P('1. Method', 'h1'),
      P('Checks were run in two places: Phase 1 (<i>data_exploration.ipynb</i>) on the raw files, and Phase 2 (<i>data_cleaning.ipynb</i>) before and after cleaning. '
        'The cleaned result was then reconciled against the two other raw files, and re-computed independently in SQL.'),
      P('2. Quality scorecard', 'h1'),
      table([['Dimension', 'Test', 'Result', 'Status'],
             ['Completeness', 'Missing values in all 10 raw columns; complete country x day grid', f'0 missing; {n_countries} x {n_days} = {fmt(n_countries*n_days)} rows = {fmt(len(c))} rows', 'Pass'],
             ['Uniqueness', 'Duplicate rows; duplicate Date + Country keys', '0 and 0', 'Pass'],
             ['Validity', 'Negative cumulative values; Active = Confirmed - Deaths - Recovered', f'0 negative cumulative; 0 identity violations; {len(neg_active)} negative Active', 'Pass with notes'],
             ['Consistency', 'Same country spelled one way; totals vs the two other files', f'{len(renamed)} names standardised; 0 mismatches vs day_wise and covid_19_clean_complete', 'Pass'],
             ['Reference data', 'ISO3, continent, population, coordinates present for every country', '187 of 187 matched', 'Pass (see DQ-5)'],
             ['Timeliness', 'How current is the data', f'Ends {last_date:%d %b %Y}; 2020 only', 'Limitation'],
             ['Accuracy', 'Agreement with an independent external source', 'Not testable here: no external source was supplied. Internal consistency is perfect.', 'Not assessed']], [2.5, 5.6, 6.6, 2.3]),
      P('3. Issue log', 'h1')]
issues = [['ID', 'Issue', 'Evidence', 'Decision', 'Result'],
 ['DQ-1', 'Source column <i>New cases</i> hides downward corrections by showing 0', f'{len(neg_cases)} country-days where cumulative Confirmed fell (total {fmt(neg_cases_tot)}). Largest: ' + '; '.join(f"{r.country_name} {r.date:%d %b} ({fmt(r.daily_new_cases)})" for r in worst.itertuples()) + f'. World net change differs from day_wise on {net_vs_source_days} days.',
  'Recompute net daily change from cumulative totals; keep source value in <i>source_new_cases</i>', 'Fixed and flagged'],
 ['DQ-2', 'Source <i>New deaths</i> and <i>New recovered</i> keep their negatives', f'{neg_deaths_rows} rows (deaths) and {neg_rec_rows} rows (recovered) negative. Our values equal the source.', 'Keep; include in <i>negative_correction_flag</i>', f'{fmt(flag_rows)} rows flagged in total'],
 ['DQ-3', 'Negative Active values', '; '.join(f"{r.country_name} {r.date:%d %b %Y}: {r.active}" for r in neg_active.itertuples()) + ' (recoveries reported above Confirmed minus Deaths)', 'Keep the reported value and flag it; zeroing it would break the Active identity', 'Flagged'],
 ['DQ-4', 'Inconsistent country names', f'{len(renamed)} names changed (table below); 3 more (Netherlands, Timor-Leste, West Bank and Gaza) needed a manual ISO mapping only', 'Standardise; keep the original in <i>source_country_name</i>', 'Fixed'],
 ['DQ-5', 'No ISO codes, continent or population in the COVID files', 'Added from the GeoNames reference. Populations are a fixed snapshot, not year-specific', 'Enrich; treat per-100,000 values as a rough comparison', 'Fixed, with limitation'],
 ['DQ-6', 'First day (22 Jan) has no previous day, so no daily change exists', 'Source also shows 0 for every country on that day', 'Set the change to 0 (baseline) so no artificial spike is created', 'Documented'],
 ['DQ-7', 'Province/State is empty for most rows in covid_19_clean_complete', f'Structural: only {len(prov[prov > 1])} countries are reported by province ({multi}). Not an error', 'Never fill with 0. Use only for coordinates (province average per country)', 'Handled'],
 ['DQ-8', 'Partial months', 'January has 10 days of data, July has 27', 'Label as Partial in <i>vw_monthly_summary</i>; compare daily averages', 'Handled'],
 ['DQ-9', 'No reporting-date field', 'Dates are report dates; delays and weekend effects cannot be separated', 'State as a limitation; use 7-day averages', 'Limitation']]
s.append(table(issues, [1.1, 3.4, 5.5, 4.6, 2.4]))
s += [P('4. Country names changed', 'h1'),
      table([['Name in raw file', 'Standardised name', 'ISO3']] + [[r.source_country_name, r.country_name, r.iso3] for r in renamed.itertuples()], [5.5, 7.5, 2.5]),
      P('5. Where the corrections occur', 'h1'),
      table([['Country', 'Days with at least one negative daily change']] + [[k, str(v)] for k, v in corr_by_country.items()], [7, 8]),
      P('6. Reconciliation of the cleaned data with the raw files', 'h1'),
      table([['Test', 'Result'],
             ['World Confirmed, Deaths, Recovered, Active vs day_wise.csv (188 days each)', '0 mismatching days in all four'],
             ['Country Confirmed / Deaths / Recovered vs covid_19_clean_complete.csv (summed over provinces)', '0 mismatching country-days; 0 unmatched rows'],
             ['Row count = countries x days', f'{fmt(len(c))} = {n_countries} x {n_days}'],
             ['Net daily changes add back to the cumulative total (every country)', 'True'],
             ['SQL view values vs the Python-cleaned file (rates and 7-day averages)', 'Equal within 0.01 (rounding of exact halves)']], [10.5, 6.5]),
      P('7. Before and after cleaning', 'h1'),
      table([['Measure', 'Raw file', 'Cleaned data'],
             ['Columns', '10', f'{c.shape[1]}'],
             ['Rows', fmt(len(c)), fmt(len(c))],
             ['Country names that differ from the standard form', f'{len(renamed)}', '0 (original kept in source_country_name)'],
             ['Rows with ISO3 / population', '0 / 0', f'{fmt(c["iso3"].notna().sum())} / {fmt(c["population"].notna().sum())}'],
             ['Hidden downward case corrections visible', '0 (shown as 0)', f'{len(neg_cases)} (in daily_new_cases and flagged)'],
             ['Rows carrying a quality flag', '0', f'{fmt(flag_rows)} correction, {len(neg_active)} negative Active']], [8, 3.5, 5.5]),
      P('8. How to use the data safely', 'h1')]
s += bullets(['Use <b>7-day averages</b>, not single days: daily values carry weekday effects and one-off corrections.',
              'Do not read <b>case fatality rate</b> as the true risk of dying. It divides confirmed deaths by confirmed cases, which depends on testing.',
              'Compare countries with <b>per-100,000</b> values and absolute counts together, and only above a sensible size (queries use 1 million people or 10,000 cases as floors).',
              'Filter on <i>negative_correction_flag</i> when a chart must not show negative bars; keep the flag when totals must add up.'])
s += [P('9. Pipeline validation and its limits', 'h1'),
      P('The four SQL scripts were checked with an Oracle SQL parser (all 41 statements parse). The views and the 16 queries were executed in DuckDB on the star-schema data and matched independent pandas results. '
        'The load script was executed in DuckDB with six Oracle date-format expressions translated by hand. <b>The scripts have not been run on an Oracle database instance</b>; '
        'run <i>create_tables.sql</i> then <i>load_data.sql</i> and compare the final check query with its expected values to confirm on your own database.')]
build(DOC / 'data_quality_report.pdf', 'Data Quality Report', s)

# ====================================================================== 3. INSIGHTS
ml = monthly.set_index('ym')
leaders = []
for ym, grp in c.groupby('ym'):
    d_ = grp['date'].max(); day = c[c['date'] == d_]; top = day.loc[day['confirmed'].idxmax()]
    leaders.append([ym + (' (partial)' if ml.loc[ym, 'coverage'] == 'Partial' else ''), f'{d_:%d %b}', top['country_name'], fmt(top['confirmed']), pct(top['confirmed']*100/day['confirmed'].sum())])
wd = weekday.set_index('name')
fri_vs_mon = (wd.loc['Fri', 'daily_new_cases'] / wd.loc['Mon', 'daily_new_cases'] - 1) * 100
reg = region.set_index('who_region')
us = top10.iloc[0]; top3_share = top10['share'].head(3).sum()
cfr_w = W['deaths'] * 100 / W['confirmed']
apr, jul, may, jun, mar = (ml.loc[k] for k in ['2020-04', '2020-07', '2020-05', '2020-06', '2020-03'])
sp = neg_cases.nsmallest(1, 'daily_new_cases').iloc[0]
s = [P('Insights', 'title'), P(f'What the data shows about COVID-19, {period}  |  all figures computed from dataset/cleaned_data.csv', 'sub')]
s.append(callout(f'<b>Headlines.</b> By {last_date:%d %b %Y} the world had <b>{fmt(W["confirmed"])}</b> confirmed cases and <b>{fmt(W["deaths"])}</b> deaths (case fatality rate {pct(cfr_w, 2)}). '
                 f'The 7-day average reached <b>{fmt(W["new_cases_7d"])}</b> new cases a day and was still rising. {top3_share:.0f}% of all cases sit in three countries and {n_for_80} countries account for 80%. '
                 f'Since April, new deaths per 100 new cases fell from {apr["deaths_per_100_new_cases"]:.1f} to {jul["deaths_per_100_new_cases"]:.1f}.'))
s += [P('1. Scale and momentum', 'h1'), img(SH / 'insight_world_daily_cases.png', 15.5)]
s += bullets([f'Average daily new cases rose from {fmt(mar["avg_daily_cases"])} in March to {fmt(apr["avg_daily_cases"])} in April, then growth slowed sharply in May (+{may["mom_pct"]:.0f}%) before re-accelerating in June (+{jun["mom_pct"]:.0f}%) and July so far (+{jul["mom_pct"]:.0f}%, partial month).',
              f'Daily numbers are noisy. The 7-day line removes the weekday pattern and shows the underlying direction: up.'])
s.append(P('<b>Caveat.</b> These are confirmed cases. A rise can reflect more testing as well as more infection, which this dataset cannot separate.', 'note'))
s += [P('2. The burden is concentrated', 'h1'), img(SH / 'insight_top10_countries.png', 12.8)]
s += bullets([f'The United States holds {us["share"]:.1f}% of world cases ({fmt(us["confirmed"])}); the top three (United States, Brazil, India) hold {top3_share:.1f}%.',
              f'{n_for_80} of {n_countries} countries make up 80% of all confirmed cases.'])
s.append(P('3. Cases rose, but deaths per new case fell', 'h1')); s.append(img(SH / 'insight_monthly_trend.png', 13.8))
s += bullets([f'April was the deadliest month so far in the data ({fmt(apr["new_deaths"])} new deaths). Since then monthly deaths stayed near {fmt(ml.loc["2020-05","new_deaths"])} to {fmt(jul["new_deaths"])} while new cases kept climbing.',
              f'New deaths per 100 new cases: {mar["deaths_per_100_new_cases"]:.1f} (Mar), {apr["deaths_per_100_new_cases"]:.1f} (Apr), {may["deaths_per_100_new_cases"]:.1f} (May), {jun["deaths_per_100_new_cases"]:.1f} (Jun), {jul["deaths_per_100_new_cases"]:.1f} (Jul, partial).'])
s.append(P('<b>Caveat.</b> The fall is consistent with wider testing, a younger case mix, better treatment and deaths being reported later than cases. This dataset has no testing, age or date-of-death information, so it cannot say which.', 'note'))
s += [P('4. Regions differ in size and in severity', 'h1'), img(SH / 'insight_who_regions.png', 12.8)]
s += bullets([f'The Americas hold {reg.loc["Americas","share"]:.1f}% of cases and the highest rate: {reg.loc["Americas","per_100k"]:.0f} cases per 100,000 people.',
              f'Europe has the highest case fatality rate ({reg.loc["Europe","cfr"]:.1f}%); Africa the lowest ({reg.loc["Africa","cfr"]:.1f}%), but with {fmt(reg.loc["Africa","confirmed"])} cases on a population of about {reg.loc["Africa","population"]/1e9:.1f} billion, '
              f'Africa\'s counts probably reflect limited testing.'])
s.append(P('5. Country extremes: read with care', 'h1'))
s.append(table([['Highest case fatality rate (10,000+ cases)', 'CFR', 'Most cases per 100,000 (1 million+ people)', 'Per 100,000'],
                *[[a.country_name, pct(a.case_fatality_rate_pct), b.country_name, fmt(b.confirmed_per_100k)] for a, b in zip(cfr_top.itertuples(), per100k_top.itertuples())]], [5.6, 2.2, 6.6, 2.6]))
s.append(P('Early in the pandemic several European countries tested mainly severe cases, which pushes the fatality rate up. Small, heavily tested Gulf states top the per-100,000 table. '
           'These are patterns in <i>reported</i> numbers, not proof of different risk.', 'note'))
s += [P('6. Hotspots: where cases are accelerating', 'h1'), img(SH / 'insight_hotspots.png', 13.2)]
s += bullets([f'Comparing the last 14 days with the 14 before, the steepest rises (with at least 1,000 cases in the earlier window) were in ' + ', '.join(f'{r.country_name} (+{r.growth_pct:.0f}%)' for r in hot.head(5).itertuples()) + '.',
              f'In absolute numbers the largest increases were in ' + ', '.join(f'{r.country_name} (+{fmt(r.change)})' for r in hot.nlargest(3, 'change').itertuples()) + '.'])
s += [P('7. Who led, and when', 'h1'),
      table([['Month', 'Month-end', 'Country with most cases', 'Confirmed', 'Share of world']] + leaders, [3.2, 2.4, 5.0, 3.2, 3.2]),
      P('China had the most cases at the end of January and February; the United States has led at every month-end since March.', 'note')]
s += [P('8. Reporting rhythm and data corrections', 'h1'), img(SH / 'insight_weekday_pattern.png', 14.0)]
s += bullets([f'Fridays report {fri_vs_mon:.0f}% more new cases than Mondays on average ({fmt(wd.loc["Fri","daily_new_cases"])} vs {fmt(wd.loc["Mon","daily_new_cases"])}). Deaths are reported least on Sundays ({fmt(wd.loc["Sun","daily_new_deaths"])}) and Mondays ({fmt(wd.loc["Mon","daily_new_deaths"])}) and most on Wednesdays ({fmt(wd.loc["Wed","daily_new_deaths"])}).',
              f'{len(neg_cases)} country-days show cumulative cases being revised <i>down</i>, the largest being {sp["country_name"]} on {sp["date"]:%d %b} ({fmt(sp["daily_new_cases"])}). The raw file shows these as 0; the cleaned data keeps them, so totals add up.'])
s += [P('9. What to do with these findings', 'h1')]
s += bullets(['<b>Track 7-day averages</b>, not daily counts, in any report or dashboard.',
              '<b>Pair absolute counts with per-100,000 rates</b> and always state the minimum size used for rankings.',
              '<b>Refresh the hotspot view weekly</b> (<i>vw_hotspots_14d</i>) and look first at countries whose recent growth is high and whose base is already large.',
              '<b>Quote case fatality rates with context</b> (testing, age structure, date) and prefer deaths per 100,000 for comparing impact.',
              '<b>Extend the data</b> with test counts, age structure and more recent dates before drawing conclusions about causes.'])
s += [P('Limitations', 'h1'), P(f'The data ends on {last_date:%d %b %Y}; every statement describes the first seven months of 2020 and may not hold later. Cases are confirmed cases and depend on testing. '
        'Populations are a fixed reference snapshot. Findings are descriptive: they show what happened in the reported numbers, not why.')]
build(DOC / 'insights.pdf', 'Insights', s)
print('pdfs done')
