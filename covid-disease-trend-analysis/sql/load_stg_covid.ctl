-- SQL*Loader control file for staging table STG_COVID_CLEANED
-- Run from the sql/ folder:
--   sqlldr userid=YOUR_USER/YOUR_PASSWORD@//localhost:1521/XEPDB1 control=load_stg_covid.ctl log=load_stg_covid.log
-- Adjust the user, password and service name to your database. TRUNCATE makes the load re-runnable.
OPTIONS (SKIP=1, ERRORS=0)
LOAD DATA
INFILE '../dataset/cleaned_data.csv'
TRUNCATE
INTO TABLE stg_covid_cleaned
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
  report_date              DATE "YYYY-MM-DD",
  country_name,
  source_country_name,
  iso3,
  continent,
  who_region,
  population,
  latitude,
  longitude,
  confirmed,
  deaths,
  recovered,
  active,
  daily_new_cases,
  daily_new_deaths,
  daily_new_recovered,
  source_new_cases,
  source_new_deaths,
  source_new_recovered,
  negative_correction_flag,
  negative_active_flag,
  case_fatality_rate_pct,
  recovery_rate_pct,
  confirmed_per_100k,
  deaths_per_100k,
  days_since_first_case,
  new_cases_7d_avg,
  new_deaths_7d_avg
)
