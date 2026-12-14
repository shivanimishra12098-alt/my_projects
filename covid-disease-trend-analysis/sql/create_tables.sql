/* =====================================================================================
   COVID-19 Disease Trend Analysis  |  Phase 3 (Oracle SQL)  |  Script 1 of 4
   File    : create_tables.sql
   Purpose : Creates the staging table and the star schema (2 dimensions + 1 fact).
   Target  : Oracle Database 12c or later (tested for syntax against 19c/21c XE rules).
   Run in  : SQL Developer ("Run Script", F5) or SQL*Plus, connected as your own schema user.
   Order   : 1) create_tables.sql  2) load_data.sql  3) create_views.sql  4) analysis_queries.sql
   ===================================================================================== */

SET ECHO ON
SET DEFINE OFF

-- ------------------------------------------------------------------------------------
-- 0. Clean re-run: drop old objects if they exist (safe to run many times)
-- ------------------------------------------------------------------------------------
BEGIN
  FOR v IN (SELECT view_name FROM user_views WHERE view_name LIKE 'VW\_%' ESCAPE '\') LOOP
    EXECUTE IMMEDIATE 'DROP VIEW ' || v.view_name;
  END LOOP;
  FOR t IN (SELECT table_name FROM user_tables
            WHERE table_name IN ('FACT_COVID_DAILY','DIM_DATE','DIM_LOCATION','STG_COVID_CLEANED')) LOOP
    EXECUTE IMMEDIATE 'DROP TABLE ' || t.table_name || ' CASCADE CONSTRAINTS PURGE';
  END LOOP;
END;
/

-- ------------------------------------------------------------------------------------
-- 1. STAGING table: a 1:1 copy of dataset/cleaned_data.csv (28 columns, same order).
--    No constraints on purpose: staging accepts whatever the file contains, the star
--    schema below enforces the rules. "date" is a reserved word, so it is report_date.
-- ------------------------------------------------------------------------------------
CREATE TABLE stg_covid_cleaned (
  report_date              DATE,
  country_name             VARCHAR2(60),
  source_country_name      VARCHAR2(60),
  iso3                     CHAR(3),
  continent                VARCHAR2(20),
  who_region               VARCHAR2(30),
  population               NUMBER(12),
  latitude                 NUMBER(9,4),
  longitude                NUMBER(9,4),
  confirmed                NUMBER(12),
  deaths                   NUMBER(12),
  recovered                NUMBER(12),
  active                   NUMBER(12),
  daily_new_cases          NUMBER(12),
  daily_new_deaths         NUMBER(12),
  daily_new_recovered      NUMBER(12),
  source_new_cases         NUMBER(12),
  source_new_deaths        NUMBER(12),
  source_new_recovered     NUMBER(12),
  negative_correction_flag NUMBER(1),
  negative_active_flag     NUMBER(1),
  case_fatality_rate_pct   NUMBER(12,4),
  recovery_rate_pct        NUMBER(12,4),
  confirmed_per_100k       NUMBER(14,4),
  deaths_per_100k          NUMBER(14,4),
  days_since_first_case    NUMBER(4),
  new_cases_7d_avg         NUMBER(14,2),
  new_deaths_7d_avg        NUMBER(14,2)
);

-- ------------------------------------------------------------------------------------
-- 2. DIM_DATE : one row per calendar day (22 Jan 2020 to 27 Jul 2020 = 188 rows)
--    date_id is the smart key YYYYMMDD (e.g. 20200122), easy to read and to join.
-- ------------------------------------------------------------------------------------
CREATE TABLE dim_date (
  date_id        NUMBER(8)     CONSTRAINT pk_dim_date PRIMARY KEY,
  full_date      DATE          NOT NULL CONSTRAINT uq_dim_date_full_date UNIQUE,
  year_num       NUMBER(4)     NOT NULL,
  quarter_num    NUMBER(1)     NOT NULL CONSTRAINT ck_dim_date_quarter CHECK (quarter_num BETWEEN 1 AND 4),
  month_num      NUMBER(2)     NOT NULL CONSTRAINT ck_dim_date_month   CHECK (month_num BETWEEN 1 AND 12),
  month_name     VARCHAR2(10)  NOT NULL,
  year_month     CHAR(7)       NOT NULL,          -- '2020-03', sorts correctly as text
  week_of_year   NUMBER(2)     NOT NULL,          -- ISO week number
  day_of_month   NUMBER(2)     NOT NULL,
  day_of_week    NUMBER(1)     NOT NULL CONSTRAINT ck_dim_date_dow CHECK (day_of_week BETWEEN 1 AND 7),  -- 1 = Monday
  day_name       VARCHAR2(10)  NOT NULL,
  is_weekend     NUMBER(1)     NOT NULL CONSTRAINT ck_dim_date_weekend CHECK (is_weekend IN (0,1)),
  day_number     NUMBER(4)     NOT NULL           -- 1 = first day in the data
);

-- ------------------------------------------------------------------------------------
-- 3. DIM_LOCATION : one row per country / region (187 rows)
-- ------------------------------------------------------------------------------------
CREATE TABLE dim_location (
  location_id          NUMBER(4)     CONSTRAINT pk_dim_location PRIMARY KEY,
  country_name         VARCHAR2(60)  NOT NULL CONSTRAINT uq_dim_location_name UNIQUE,   -- standardised name
  source_country_name  VARCHAR2(60)  NOT NULL,                                          -- name as in the raw file
  iso3                 CHAR(3)       NOT NULL CONSTRAINT uq_dim_location_iso3 UNIQUE,
  continent            VARCHAR2(20)  NOT NULL,
  who_region           VARCHAR2(30)  NOT NULL,
  population           NUMBER(12)    NOT NULL CONSTRAINT ck_dim_location_pop CHECK (population > 0),
  latitude             NUMBER(9,4),
  longitude            NUMBER(9,4)
);

-- ------------------------------------------------------------------------------------
-- 4. FACT_COVID_DAILY : one row per country per day (35,156 rows = 187 x 188)
--    "Grain" = one country on one date. Cumulative columns come straight from the source.
--    daily_new_* are NET changes and can be negative (data corrections).
--    active can be slightly negative in the source (2 rows), so it has no >= 0 check.
-- ------------------------------------------------------------------------------------
CREATE TABLE fact_covid_daily (
  date_id                   NUMBER(8)  NOT NULL CONSTRAINT fk_fact_date     REFERENCES dim_date (date_id),
  location_id               NUMBER(4)  NOT NULL CONSTRAINT fk_fact_location REFERENCES dim_location (location_id),
  confirmed                 NUMBER(12) NOT NULL CONSTRAINT ck_fact_confirmed CHECK (confirmed >= 0),
  deaths                    NUMBER(12) NOT NULL CONSTRAINT ck_fact_deaths    CHECK (deaths >= 0),
  recovered                 NUMBER(12) NOT NULL CONSTRAINT ck_fact_recovered CHECK (recovered >= 0),
  active                    NUMBER(12) NOT NULL,
  daily_new_cases           NUMBER(12) NOT NULL,
  daily_new_deaths          NUMBER(12) NOT NULL,
  daily_new_recovered       NUMBER(12) NOT NULL,
  source_new_cases          NUMBER(12) NOT NULL,
  source_new_deaths         NUMBER(12) NOT NULL,
  source_new_recovered      NUMBER(12) NOT NULL,
  negative_correction_flag  NUMBER(1)  NOT NULL CONSTRAINT ck_fact_negcorr   CHECK (negative_correction_flag IN (0,1)),
  negative_active_flag      NUMBER(1)  NOT NULL CONSTRAINT ck_fact_negactive CHECK (negative_active_flag IN (0,1)),
  CONSTRAINT pk_fact_covid_daily PRIMARY KEY (date_id, location_id)
);

-- Foreign-key columns are indexed so joins and per-country scans stay fast
-- (the primary key already covers date_id first).
CREATE INDEX ix_fact_covid_location ON fact_covid_daily (location_id, date_id);
CREATE INDEX ix_dim_location_region ON dim_location (who_region);

-- ------------------------------------------------------------------------------------
-- 5. Quick check: four tables should be listed
-- ------------------------------------------------------------------------------------
SELECT table_name FROM user_tables
WHERE table_name IN ('STG_COVID_CLEANED','DIM_DATE','DIM_LOCATION','FACT_COVID_DAILY')
ORDER BY table_name;
