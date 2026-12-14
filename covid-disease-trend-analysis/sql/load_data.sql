/* =====================================================================================
   COVID-19 Disease Trend Analysis  |  Phase 3 (Oracle SQL)  |  Script 2 of 4
   File    : load_data.sql
   Purpose : (A) get dataset/cleaned_data.csv into the staging table,
             (B) fill DIM_DATE, DIM_LOCATION and FACT_COVID_DAILY from staging,
             (C) prove the load is complete and consistent.
   Needs   : create_tables.sql has been run.
   ===================================================================================== */

SET ECHO ON
SET DEFINE OFF

/* -------------------------------------------------------------------------------------
   PART A. Load the CSV into STG_COVID_CLEANED.  Pick ONE of the three options.

   Option 1  SQL Developer (easiest, no setup)
             Right-click table STG_COVID_CLEANED > Import Data > choose cleaned_data.csv
             > Header = checked > Date format = YYYY-MM-DD > map columns by position > Finish.

   Option 2  SQL*Loader (command line, fast, repeatable)
             sqlldr userid=USER/PASSWORD@//localhost:1521/XEPDB1 control=load_stg_covid.ctl log=load_stg_covid.log

   Option 3  External table (the file must be on the DATABASE SERVER; replace the folder path first):
             CREATE OR REPLACE DIRECTORY covid_dir AS 'C:\covid\dataset';
             -- then create an ORGANIZATION EXTERNAL table over cleaned_data.csv and
             -- INSERT INTO stg_covid_cleaned SELECT ... FROM that table.
   ------------------------------------------------------------------------------------- */

-- Stop here if staging is empty or incomplete. Expected: 35156
SELECT COUNT(*) AS staging_rows FROM stg_covid_cleaned;

/* -------------------------------------------------------------------------------------
   PART B. Build the star schema from staging (re-runnable: the tables are emptied first)
   ------------------------------------------------------------------------------------- */
DELETE FROM fact_covid_daily;
DELETE FROM dim_location;
DELETE FROM dim_date;

-- B1. DIM_DATE : one row per distinct date; calendar attributes are derived with Oracle date functions.
--     TRUNC(d,'IW') is the Monday of that ISO week, so (d - Monday + 1) gives 1 = Monday ... 7 = Sunday
--     whatever the database NLS_TERRITORY is set to.
INSERT INTO dim_date (date_id, full_date, year_num, quarter_num, month_num, month_name, year_month,
                      week_of_year, day_of_month, day_of_week, day_name, is_weekend, day_number)
SELECT TO_NUMBER(TO_CHAR(x.report_date, 'YYYYMMDD'))                              AS date_id,
       x.report_date                                                              AS full_date,
       EXTRACT(YEAR  FROM x.report_date)                                          AS year_num,
       TO_NUMBER(TO_CHAR(x.report_date, 'Q'))                                     AS quarter_num,
       EXTRACT(MONTH FROM x.report_date)                                          AS month_num,
       TO_CHAR(x.report_date, 'FMMonth', 'NLS_DATE_LANGUAGE=ENGLISH')             AS month_name,
       TO_CHAR(x.report_date, 'YYYY-MM')                                          AS year_month,
       TO_NUMBER(TO_CHAR(x.report_date, 'IW'))                                    AS week_of_year,
       EXTRACT(DAY FROM x.report_date)                                            AS day_of_month,
       x.report_date - TRUNC(x.report_date, 'IW') + 1                             AS day_of_week,
       TO_CHAR(x.report_date, 'FMDay', 'NLS_DATE_LANGUAGE=ENGLISH')               AS day_name,
       CASE WHEN x.report_date - TRUNC(x.report_date, 'IW') + 1 >= 6 THEN 1 ELSE 0 END AS is_weekend,
       DENSE_RANK() OVER (ORDER BY x.report_date)                                 AS day_number
FROM  (SELECT DISTINCT TRUNC(report_date) AS report_date FROM stg_covid_cleaned) x;

-- B2. DIM_LOCATION : one row per country. location_id = alphabetical position of the standardised name.
INSERT INTO dim_location (location_id, country_name, source_country_name, iso3, continent,
                          who_region, population, latitude, longitude)
SELECT ROW_NUMBER() OVER (ORDER BY y.country_name) AS location_id,
       y.country_name, y.source_country_name, y.iso3, y.continent, y.who_region,
       y.population, y.latitude, y.longitude
FROM  (SELECT DISTINCT country_name, source_country_name, iso3, continent, who_region,
                       population, latitude, longitude
       FROM stg_covid_cleaned) y;

-- B3. FACT_COVID_DAILY : swap the text keys for the surrogate keys.
INSERT INTO fact_covid_daily (date_id, location_id, confirmed, deaths, recovered, active,
                              daily_new_cases, daily_new_deaths, daily_new_recovered,
                              source_new_cases, source_new_deaths, source_new_recovered,
                              negative_correction_flag, negative_active_flag)
SELECT TO_NUMBER(TO_CHAR(s.report_date, 'YYYYMMDD')), l.location_id,
       s.confirmed, s.deaths, s.recovered, s.active,
       s.daily_new_cases, s.daily_new_deaths, s.daily_new_recovered,
       s.source_new_cases, s.source_new_deaths, s.source_new_recovered,
       s.negative_correction_flag, s.negative_active_flag
FROM   stg_covid_cleaned s
JOIN   dim_location l ON l.country_name = s.country_name;

COMMIT;

-- Refresh optimizer statistics so the views and queries get good plans
BEGIN
  DBMS_STATS.GATHER_TABLE_STATS(USER, 'DIM_DATE');
  DBMS_STATS.GATHER_TABLE_STATS(USER, 'DIM_LOCATION');
  DBMS_STATS.GATHER_TABLE_STATS(USER, 'FACT_COVID_DAILY');
END;
/

/* -------------------------------------------------------------------------------------
   PART C. Load verification. Every check below should return the "expected" value.
   ------------------------------------------------------------------------------------- */
SELECT 'staging rows'                      AS check_name, COUNT(*) AS actual, 35156 AS expected FROM stg_covid_cleaned
UNION ALL SELECT 'dim_date rows',          COUNT(*), 188   FROM dim_date
UNION ALL SELECT 'dim_location rows',      COUNT(*), 187   FROM dim_location
UNION ALL SELECT 'fact rows',              COUNT(*), 35156 FROM fact_covid_daily
UNION ALL SELECT 'fact rows without a date',
         COUNT(*), 0 FROM fact_covid_daily f WHERE NOT EXISTS (SELECT 1 FROM dim_date d WHERE d.date_id = f.date_id)
UNION ALL SELECT 'fact rows without a location',
         COUNT(*), 0 FROM fact_covid_daily f WHERE NOT EXISTS (SELECT 1 FROM dim_location l WHERE l.location_id = f.location_id)
UNION ALL SELECT 'identity broken (active <> confirmed-deaths-recovered)',
         COUNT(*), 0 FROM fact_covid_daily WHERE active <> confirmed - deaths - recovered
UNION ALL SELECT 'rows flagged negative correction', COUNT(*), 144 FROM fact_covid_daily WHERE negative_correction_flag = 1
UNION ALL SELECT 'rows flagged negative active',     COUNT(*), 2   FROM fact_covid_daily WHERE negative_active_flag = 1
UNION ALL SELECT 'world confirmed on 2020-07-27 (should equal day_wise.csv)',
         SUM(confirmed), 16480485 FROM fact_covid_daily WHERE date_id = 20200727;
