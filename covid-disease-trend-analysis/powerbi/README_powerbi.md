# Power BI dashboard: build notes

`covid_dashboard.pbix` is **completed**: it was built in Power BI Desktop from the files in this folder and has three pages
(Overview, Country Explorer, Trends and Growth). The Overview cards were checked against the SQL results (step 6).
The steps below record how it was built, so it can be rebuilt or extended.

| File | Purpose |
|---|---|
| `power_query.m` | Loads the three star-schema tables (CSV, or Oracle as an alternative) |
| `measures.dax` | All measures, with comments on why cumulative columns need special handling |
| `covid_theme.json` | Colour theme (View > Themes > Browse for themes) |
| `dashboard_preview.png` | Reference preview of the layout (rendered with Python from the same data) |

## 1. Load the data
1. Power BI Desktop > **Home > Transform data > Manage parameters > New**: name `DataFolder`, type Text, value = full path of `dataset\star_schema`.
2. Create three blank queries and paste the three blocks from `power_query.m` (names must be `dim_date`, `dim_location`, `fact_covid_daily`). **Close & Apply**.
   *Using Oracle instead?* Run the `sql/` scripts first, then Get data > Oracle database and pick the three tables; rename columns to lower case.

## 2. Model
* Relationships (Model view): `fact_covid_daily[date_id]` to `dim_date[date_id]`, and `fact_covid_daily[location_id]` to `dim_location[location_id]`. Many-to-one, single direction, both active.
* Select `dim_date` > **Table tools > Mark as date table** > `full_date`.
* Sort `dim_date[month_name]` by `month_num`, and `day_name` by `day_of_week`.
* Data categories: `dim_location[country_name]` = Country/Region, `iso3` = Country (or leave Country/Region), `latitude` = Latitude, `longitude` = Longitude.
* Hide the key columns (`date_id`, `location_id`) in the fact table; hide the `source_*` columns unless you build the Data Quality page.

## 3. Measures
Home > Enter data > create an empty table `_Measures`. Add every measure in `measures.dax`. Formats: Confirmed/Deaths/Recovered/Active/New Cases = whole number with thousands separator;
`Case Fatality Rate %`, `Recovery Rate %`, `Share of World Cases %`, `Hotspot Growth %`, `Avg Daily Cases MoM %` = percentage.

## 4. Theme
View > Themes > Browse for themes > `covid_theme.json`.

## 5. Report pages (build these three)
No date slicer is needed on page 1: the KPI cards show the latest day by default.

**Page 1 Overview** (matches `dashboard_preview.png`)
| Visual | Fields |
|---|---|
| 6 cards | `Confirmed`, `Deaths`, `Recovered`, `Active`, `Case Fatality Rate %`, `New Cases 7D Avg` |
| Text box / card | `Data As Of Label` |
| Combo (columns + line) | X `dim_date[full_date]`; columns `New Cases`; line `New Cases 7D Avg` |
| Bar chart (Top N = 10 by `Confirmed`) | Y `dim_location[country_name]`, X `Confirmed` |
| Bar chart | Y `dim_location[who_region]`, X `Share of World Cases %` |
| Map (bubble) | Location `country_name` (or lat/long), size `Confirmed` |
| Slicers | `dim_location[who_region]`, `dim_location[continent]` |

**Page 2 Country Explorer**: slicer `country_name`; cards `Confirmed`, `Deaths`, `Case Fatality Rate %`, `Confirmed per 100K`, `Peak Daily Cases`; line chart of `Confirmed` and `Deaths` over `full_date`; table of countries with `Confirmed`, `Deaths`, `Case Fatality Rate %`, `Confirmed per 100K`, `Rank by Confirmed`.
Tip: add a visual-level filter `Confirmed >= 10000` on the fatality ranking, and `population >= 1,000,000` on per-100K rankings, as the SQL does.

**Page 3 Trends and Growth**: columns `Avg Daily New Cases` by `dim_date[year_month]` with `Avg Daily Cases MoM %` as tooltip (January and July are partial months, say so in a subtitle); column chart of `New Cases` by `day_name` (weekday pattern); hotspots table with `country_name`, `Cases Prev 14D`, `Cases Last 14D`, `Hotspot Growth %`, filtered to `Cases Prev 14D >= 1000`, sorted by growth.

## 6. Check your numbers (do not skip)
On the latest date these cards must read exactly as in `sql/analysis_queries.sql` Q1:
**Confirmed 16,480,485 | Deaths 654,036 | Recovered 9,468,087 | Active 6,358,362 | Case fatality rate 3.97%**.
United States = 4,290,259 confirmed (top of the bar chart). If a card is off, the usual cause is a missing relationship or `dim_date` not marked as the date table.

## 7. Save and share
File > Save as `covid_dashboard.pbix` into this folder. Take screenshots of each page into `screenshots/`.
