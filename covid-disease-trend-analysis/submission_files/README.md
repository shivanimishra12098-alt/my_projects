# COVID-19 Disease Trend Analysis Using Python, Oracle SQL and Power BI

An end-to-end analytics project on country-level COVID-19 data (**22 Jan to 27 Jul 2020, 187 countries, 35,156 country-day rows**): explore, clean, model, query, visualise and document.

## Headline results (as of 27 Jul 2020)
* **16,480,485** confirmed cases, **654,036** deaths, **9,468,087** recovered; case fatality rate **3.97%**.
* The 7-day average reached **252,409** new cases a day and was still rising.
* The **United States, Brazil and India hold 49.8%** of all cases; **18 countries** make up 80%.
* Since April, new deaths per 100 new cases fell from **7.9 to 2.4** (reasons cannot be determined from this data).
* The source file hides **33** downward case corrections (total -21,022) by showing them as 0; the cleaned data keeps and flags them.

Full detail: `documentation/insights.pdf`.

## Project status
| Deliverable | Status |
|---|---|
| Raw data + EDA notebook (Phase 1) | Included (your original files) |
| `python/data_cleaning.ipynb`, `dataset/cleaned_data.csv`, star-schema CSVs | **Done, executed** |
| `sql/` four scripts (+ SQL*Loader control file) | **Done.** Parsed as Oracle SQL; views and queries run and cross-checked (see Verification). **Not run on a live Oracle instance** |
| `documentation/` problem statement, ER diagram, data quality report, insights | **Done** |
| `powerbi/covid_dashboard.pbix` | **Done.** Built in Power BI Desktop (pages: Overview, Country Explorer, Trends and Growth). Overview cards were checked against the SQL/Python totals (16,480,485 / 654,036 / 9,468,087 / 6,358,362 / 3.97%). The M, DAX and spec files in `powerbi/` document how it was built |

## Folder structure
```
COVID-Disease-Trend-Analysis/
├── dataset/
│   ├── raw/                      original 3 files (never modified)
│   ├── raw_data.csv              untouched copy of full_grouped.csv, written by data_cleaning.ipynb (Step 1) as the Phase 2 starting point
│   ├── cleaned_data.csv          flat cleaned table, 28 columns
│   └── star_schema/              dim_date.csv, dim_location.csv, fact_covid_daily.csv
├── python/
│   ├── data_exploration.ipynb    Phase 1 (EDA)
│   └── data_cleaning.ipynb       Phase 2 (cleaning, enrichment, validation, export)
├── sql/
│   ├── create_tables.sql         staging + star schema (Oracle 12c+)
│   ├── load_data.sql             load staging, build dims and fact, verification checks
│   ├── load_stg_covid.ctl        SQL*Loader control file used by load_data.sql
│   ├── create_views.sql          8 reporting views
│   └── analysis_queries.sql      16 business questions
├── powerbi/                      covid_dashboard.pbix, M/DAX files, theme, build spec, dashboard_preview.png
├── documentation/                problem_statement.pdf, er_diagram.png, data_quality_report.pdf, insights.pdf
├── screenshots/                  EDA chart and insight charts
├── scripts/                      Python that regenerates the figures and PDFs
├── requirements.txt              Python packages needed
├── LICENSE                       MIT (code and documents); data keeps its Kaggle licence
├── .gitignore
└── README.md
```

## How to run
**Python (Phases 1 and 2).** `pip install -r requirements.txt`, open `python/` in Jupyter and run `data_exploration.ipynb`, then `data_cleaning.ipynb` (top to bottom). Paths are relative to `python/`.

**Oracle SQL (Phase 3).** Connect as your schema user (SQL Developer or SQL*Plus), then run in order:
1. `sql/create_tables.sql`
2. Load the CSV into `STG_COVID_CLEANED` (SQL Developer import wizard, or `sqlldr ... control=load_stg_covid.ctl` from the `sql/` folder), then `sql/load_data.sql`. Its last query lists each check next to its expected value (35,156 / 188 / 187 / 35,156 / 0 / 0 / 0 / 144 / 2 / 16,480,485).
3. `sql/create_views.sql`
4. `sql/analysis_queries.sql` (run one query at a time)

**Power BI (Phase 4).** Open `powerbi/covid_dashboard.pbix`. If the data fails to load, go to Home > Transform data > Manage parameters and set `DataFolder` to the full path of `dataset\star_schema` on your computer. The build steps are in `powerbi/README_powerbi.md`.

**Regenerate documents.** `cd scripts && python make_figures.py && python make_pdfs.py` (needs matplotlib, reportlab, graphviz and the Graphviz `dot` program).

## Data model
Star schema: `FACT_COVID_DAILY` (one country on one date) joined to `DIM_DATE` and `DIM_LOCATION`. See `documentation/er_diagram.png`.

Key cleaning decisions (details in `documentation/data_quality_report.pdf`):
* `daily_new_*` are **net** daily changes and may be negative; the source's own values are kept in `source_new_*`.
* Negative `Active` (2 rows) is kept and flagged, not zeroed.
* The first day's change is 0 (baseline), so no artificial spike appears.
* Country names are standardised (7 changed); ISO3, continent and population come from the GeoNames reference.

## Verification (what was and was not tested)
* Cleaned world totals equal `day_wise.csv` on all 188 days; country totals equal `covid_19_clean_complete.csv` on every row (0 mismatches).
* All 41 SQL statements parse with an Oracle SQL parser (sqlglot). The 8 views and 16 queries were executed in DuckDB on the star-schema data; results matched independent pandas calculations. The load script's inserts were run in DuckDB (six Oracle date-format expressions translated by hand) and produced tables identical to the Python-built CSVs.
* **Power BI:** the Overview cards in the built dashboard match the SQL/Python totals above.
* **Not tested:** execution on a real Oracle database and the SQL*Loader control file. Please run the check queries in `sql/load_data.sql` on your own Oracle setup.

## Limitations
* Data ends 27 Jul 2020, so findings describe the first seven months of 2020 only; January and July are partial months.
* Confirmed cases depend on testing; rates are not directly comparable between countries.
* Populations are a fixed GeoNames snapshot; per-100,000 values are rough comparisons.
* Only 3 of the original 6 Kaggle files were available (`country_wise_latest`, `usa_county_wise`, `worldometer_data` were not), so those are not used.
* No reporting-date field exists, so reporting delays cannot be measured.

## Data sources
COVID-19 country time series (Kaggle "Corona Virus Report" files: `full_grouped.csv`, `covid_19_clean_complete.csv`, `day_wise.csv`); country reference data from the GeoNames-based `geonamescache` Python package.
