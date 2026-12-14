/* =====================================================================================
   COVID-19 Disease Trend Analysis  |  Phase 3 (Oracle SQL)  |  Script 3 of 4
   File    : create_views.sql
   Purpose : Reusable reporting views on top of the star schema. Power BI can read these
             directly (or the star-schema tables), and analysis_queries.sql builds on them.
   Needs   : create_tables.sql and load_data.sql have been run.
   Views   : 1 vw_covid_country_daily   country x day, with rates and 7-day averages (main view)
             2 vw_global_daily          world totals per day, with 7-day averages
             3 vw_monthly_summary       month-wise trend, with Full / Partial coverage label
             4 vw_country_latest        latest snapshot per country with ranks
             5 vw_who_region_summary    latest snapshot per WHO region
             6 vw_country_peak          each country's worst single day
             7 vw_hotspots_14d          last 14 days versus the 14 days before
             8 vw_data_quality_flags    every row that carries a quality flag
   ===================================================================================== */

SET ECHO ON

-- ------------------------------------------------------------------------------------
-- 1. vw_covid_country_daily : the "one big table" view (fact + both dimensions + metrics)
--    NULLIF(x,0) turns a zero divisor into NULL, so a country with 0 cases gets a NULL
--    rate instead of a divide-by-zero error. The 7-day average is only shown once a full
--    window of 7 days exists (COUNT(*) = 7), matching the Python cleaning notebook.
-- ------------------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_covid_country_daily AS
SELECT f.date_id,
       d.full_date,
       d.year_month,
       d.day_number,
       l.location_id,
       l.country_name,
       l.iso3,
       l.continent,
       l.who_region,
       l.population,
       l.latitude,
       l.longitude,
       f.confirmed,
       f.deaths,
       f.recovered,
       f.active,
       f.daily_new_cases,
       f.daily_new_deaths,
       f.daily_new_recovered,
       f.negative_correction_flag,
       f.negative_active_flag,
       ROUND(f.deaths    * 100 / NULLIF(f.confirmed, 0), 4)   AS case_fatality_rate_pct,
       ROUND(f.recovered * 100 / NULLIF(f.confirmed, 0), 4)   AS recovery_rate_pct,
       ROUND(f.confirmed * 100000 / l.population, 4)          AS confirmed_per_100k,
       ROUND(f.deaths    * 100000 / l.population, 4)          AS deaths_per_100k,
       CASE WHEN COUNT(*) OVER (PARTITION BY f.location_id ORDER BY f.date_id
                                ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) = 7
            THEN ROUND(AVG(f.daily_new_cases) OVER (PARTITION BY f.location_id ORDER BY f.date_id
                                ROWS BETWEEN 6 PRECEDING AND CURRENT ROW), 2) END  AS new_cases_7d_avg,
       CASE WHEN COUNT(*) OVER (PARTITION BY f.location_id ORDER BY f.date_id
                                ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) = 7
            THEN ROUND(AVG(f.daily_new_deaths) OVER (PARTITION BY f.location_id ORDER BY f.date_id
                                ROWS BETWEEN 6 PRECEDING AND CURRENT ROW), 2) END  AS new_deaths_7d_avg
FROM   fact_covid_daily f
JOIN   dim_date     d ON d.date_id     = f.date_id
JOIN   dim_location l ON l.location_id = f.location_id;

-- ------------------------------------------------------------------------------------
-- 2. vw_global_daily : the whole world, one row per day
-- ------------------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_global_daily AS
SELECT d.date_id,
       d.full_date,
       d.year_month,
       d.week_of_year,
       d.day_number,
       SUM(f.confirmed)             AS confirmed,
       SUM(f.deaths)                AS deaths,
       SUM(f.recovered)             AS recovered,
       SUM(f.active)                AS active,
       SUM(f.daily_new_cases)       AS new_cases,
       SUM(f.daily_new_deaths)      AS new_deaths,
       SUM(f.daily_new_recovered)   AS new_recovered,
       COUNT(DISTINCT CASE WHEN f.confirmed > 0 THEN f.location_id END)  AS countries_with_cases,
       ROUND(SUM(f.deaths)    * 100 / NULLIF(SUM(f.confirmed), 0), 4)    AS case_fatality_rate_pct,
       ROUND(SUM(f.recovered) * 100 / NULLIF(SUM(f.confirmed), 0), 4)    AS recovery_rate_pct,
       CASE WHEN COUNT(*) OVER (ORDER BY d.date_id ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) = 7
            THEN ROUND(AVG(SUM(f.daily_new_cases)) OVER (ORDER BY d.date_id
                                ROWS BETWEEN 6 PRECEDING AND CURRENT ROW), 2) END   AS new_cases_7d_avg,
       CASE WHEN COUNT(*) OVER (ORDER BY d.date_id ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) = 7
            THEN ROUND(AVG(SUM(f.daily_new_deaths)) OVER (ORDER BY d.date_id
                                ROWS BETWEEN 6 PRECEDING AND CURRENT ROW), 2) END   AS new_deaths_7d_avg
FROM   fact_covid_daily f
JOIN   dim_date d ON d.date_id = f.date_id
GROUP  BY d.date_id, d.full_date, d.year_month, d.week_of_year, d.day_number;

-- ------------------------------------------------------------------------------------
-- 3. vw_monthly_summary : month-wise trend.
--    The data starts on 22 Jan and ends on 27 Jul 2020, so January and July are PARTIAL months.
--    month_coverage says so; compare months with avg_daily_new_cases, not with raw totals.
-- ------------------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_monthly_summary AS
SELECT m.year_month,
       m.first_date,
       m.last_date,
       m.days_in_data,
       m.days_in_month,
       CASE WHEN m.days_in_data < m.days_in_month THEN 'Partial' ELSE 'Full' END  AS month_coverage,
       SUM(g.new_cases)                                    AS new_cases,
       SUM(g.new_deaths)                                   AS new_deaths,
       SUM(g.new_recovered)                                AS new_recovered,
       ROUND(SUM(g.new_cases)  / m.days_in_data, 0)        AS avg_daily_new_cases,
       ROUND(SUM(g.new_deaths) / m.days_in_data, 0)        AS avg_daily_new_deaths,
       MAX(CASE WHEN g.full_date = m.last_date THEN g.confirmed END)  AS month_end_confirmed,
       MAX(CASE WHEN g.full_date = m.last_date THEN g.deaths    END)  AS month_end_deaths,
       MAX(CASE WHEN g.full_date = m.last_date THEN g.recovered END)  AS month_end_recovered
FROM  (SELECT year_month,
              MIN(full_date)                           AS first_date,
              MAX(full_date)                           AS last_date,
              COUNT(*)                                 AS days_in_data,
              EXTRACT(DAY FROM LAST_DAY(MIN(full_date))) AS days_in_month
       FROM   dim_date
       GROUP  BY year_month) m
JOIN   vw_global_daily g ON g.year_month = m.year_month
GROUP  BY m.year_month, m.first_date, m.last_date, m.days_in_data, m.days_in_month;

-- ------------------------------------------------------------------------------------
-- 4. vw_country_latest : newest day in the data, one row per country, with rankings
-- ------------------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_country_latest AS
SELECT c.full_date                                                    AS as_of_date,
       c.country_name,
       c.iso3,
       c.continent,
       c.who_region,
       c.population,
       c.confirmed,
       c.deaths,
       c.recovered,
       c.active,
       c.case_fatality_rate_pct,
       c.recovery_rate_pct,
       c.confirmed_per_100k,
       c.deaths_per_100k,
       c.new_cases_7d_avg,
       RANK() OVER (ORDER BY c.confirmed DESC)                        AS rank_confirmed,
       RANK() OVER (ORDER BY c.deaths DESC)                           AS rank_deaths,
       RANK() OVER (ORDER BY c.confirmed_per_100k DESC)               AS rank_per_100k
FROM   vw_covid_country_daily c
WHERE  c.date_id = (SELECT MAX(date_id) FROM fact_covid_daily);

-- ------------------------------------------------------------------------------------
-- 5. vw_who_region_summary : latest snapshot per WHO region
-- ------------------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_who_region_summary AS
SELECT r.who_region,
       r.countries,
       r.population,
       r.confirmed,
       r.deaths,
       r.recovered,
       r.active,
       ROUND(r.deaths    * 100 / NULLIF(r.confirmed, 0), 2)           AS case_fatality_rate_pct,
       ROUND(r.recovered * 100 / NULLIF(r.confirmed, 0), 2)           AS recovery_rate_pct,
       ROUND(r.confirmed * 100000 / r.population, 1)                  AS confirmed_per_100k,
       ROUND(r.confirmed * 100 / SUM(r.confirmed) OVER (), 2)         AS share_of_global_cases_pct
FROM  (SELECT who_region,
              COUNT(*)        AS countries,
              SUM(population) AS population,
              SUM(confirmed)  AS confirmed,
              SUM(deaths)     AS deaths,
              SUM(recovered)  AS recovered,
              SUM(active)     AS active
       FROM   vw_country_latest
       GROUP  BY who_region) r;

-- ------------------------------------------------------------------------------------
-- 6. vw_country_peak : each country's single worst day (highest NET daily new cases).
--    Ties are broken by the earlier date.
-- ------------------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_country_peak AS
SELECT p.country_name,
       p.iso3,
       p.who_region,
       p.full_date           AS peak_date,
       p.daily_new_cases     AS peak_daily_cases,
       p.day_number          AS peak_day_number
FROM  (SELECT c.*,
              ROW_NUMBER() OVER (PARTITION BY c.location_id
                                 ORDER BY c.daily_new_cases DESC, c.full_date) AS rn
       FROM   vw_covid_country_daily c) p
WHERE  p.rn = 1;

-- ------------------------------------------------------------------------------------
-- 7. vw_hotspots_14d : new cases in the last 14 days of the data versus the 14 days before.
--    Windows are built from day_number, so no date arithmetic is needed.
-- ------------------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_hotspots_14d AS
SELECT t.country_name,
       t.iso3,
       t.who_region,
       t.cases_last_14d,
       t.cases_prev_14d,
       t.cases_last_14d - t.cases_prev_14d                                    AS abs_change,
       ROUND((t.cases_last_14d - t.cases_prev_14d) * 100 / NULLIF(t.cases_prev_14d, 0), 1)  AS growth_pct
FROM  (SELECT l.country_name,
              l.iso3,
              l.who_region,
              SUM(CASE WHEN d.day_number >  b.last_day - 14 THEN f.daily_new_cases ELSE 0 END)                        AS cases_last_14d,
              SUM(CASE WHEN d.day_number BETWEEN b.last_day - 27 AND b.last_day - 14 THEN f.daily_new_cases ELSE 0 END) AS cases_prev_14d
       FROM   fact_covid_daily f
       JOIN   dim_date d     ON d.date_id     = f.date_id
       JOIN   dim_location l ON l.location_id = f.location_id
       CROSS  JOIN (SELECT MAX(day_number) AS last_day FROM dim_date) b
       GROUP  BY l.country_name, l.iso3, l.who_region) t;

-- ------------------------------------------------------------------------------------
-- 8. vw_data_quality_flags : audit list of every flagged value (feeds the data quality report)
-- ------------------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_data_quality_flags AS
SELECT d.full_date, l.country_name, 'NEGATIVE_CASE_CORRECTION'      AS issue_type, f.daily_new_cases     AS issue_value
FROM   fact_covid_daily f JOIN dim_date d ON d.date_id = f.date_id JOIN dim_location l ON l.location_id = f.location_id
WHERE  f.daily_new_cases < 0
UNION ALL
SELECT d.full_date, l.country_name, 'NEGATIVE_DEATH_CORRECTION',     f.daily_new_deaths
FROM   fact_covid_daily f JOIN dim_date d ON d.date_id = f.date_id JOIN dim_location l ON l.location_id = f.location_id
WHERE  f.daily_new_deaths < 0
UNION ALL
SELECT d.full_date, l.country_name, 'NEGATIVE_RECOVERED_CORRECTION', f.daily_new_recovered
FROM   fact_covid_daily f JOIN dim_date d ON d.date_id = f.date_id JOIN dim_location l ON l.location_id = f.location_id
WHERE  f.daily_new_recovered < 0
UNION ALL
SELECT d.full_date, l.country_name, 'NEGATIVE_ACTIVE',               f.active
FROM   fact_covid_daily f JOIN dim_date d ON d.date_id = f.date_id JOIN dim_location l ON l.location_id = f.location_id
WHERE  f.active < 0;

-- ------------------------------------------------------------------------------------
-- Check: eight views should be listed, all VALID
-- ------------------------------------------------------------------------------------
SELECT object_name AS view_name, status FROM user_objects
WHERE  object_type = 'VIEW' AND object_name LIKE 'VW\_%' ESCAPE '\'
ORDER  BY object_name;
