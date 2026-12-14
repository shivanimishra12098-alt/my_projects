/* =====================================================================================
   COVID-19 Disease Trend Analysis  |  Phase 3 (Oracle SQL)  |  Script 4 of 4
   File    : analysis_queries.sql
   Purpose : 16 business questions answered in SQL. Each one states the question, then the query.
   Needs   : create_views.sql has been run.
   Data    : 22 Jan 2020 to 27 Jul 2020 (188 days, 187 countries). Results describe THIS period only.
   Reading guide:
     - "daily new cases" are NET daily changes (can be negative when a country revises totals down)
     - per-100k figures use fixed GeoNames populations, so treat them as a rough comparison
   Run each query on its own (SQL Developer: put the cursor inside it and press Ctrl+Enter).
   ===================================================================================== */

-- =====================================================================================
-- SECTION A. Where do we stand? (snapshot at the latest date)
-- =====================================================================================

-- Q1. What are the world totals on the last day of data?
SELECT d.full_date                                                          AS as_of_date,
       SUM(f.confirmed)                                                     AS confirmed,
       SUM(f.deaths)                                                        AS deaths,
       SUM(f.recovered)                                                     AS recovered,
       SUM(f.active)                                                        AS active,
       ROUND(SUM(f.deaths)    * 100 / SUM(f.confirmed), 2)                  AS case_fatality_pct,
       ROUND(SUM(f.recovered) * 100 / SUM(f.confirmed), 2)                  AS recovery_pct,
       COUNT(DISTINCT CASE WHEN f.confirmed > 0 THEN f.location_id END)     AS countries_with_cases
FROM   fact_covid_daily f
JOIN   dim_date d ON d.date_id = f.date_id
WHERE  f.date_id = (SELECT MAX(date_id) FROM fact_covid_daily)
GROUP  BY d.full_date;

-- Q2. Which 10 countries have the most confirmed cases, and what share of the world total is that?
SELECT country_name,
       confirmed,
       deaths,
       ROUND(confirmed * 100 / SUM(confirmed) OVER (), 2)                   AS share_of_world_cases_pct
FROM   vw_country_latest
ORDER  BY confirmed DESC
FETCH  FIRST 10 ROWS ONLY;

-- Q3. Pareto check: how many countries make up 80% of all confirmed cases?
WITH ranked AS (
  SELECT country_name,
         confirmed,
         ROW_NUMBER() OVER (ORDER BY confirmed DESC, country_name)          AS rank_no,
         ROUND(SUM(confirmed) OVER (ORDER BY confirmed DESC, country_name
                                    ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
               * 100 / SUM(confirmed) OVER (), 2)                           AS cumulative_share_pct
  FROM   vw_country_latest
)
SELECT rank_no, country_name, confirmed, cumulative_share_pct
FROM   ranked
WHERE  rank_no <= (SELECT MIN(rank_no) FROM ranked WHERE cumulative_share_pct >= 80)
ORDER  BY rank_no;

-- Q4. Which countries have the highest case fatality rate? (only countries with 10,000+ cases,
--     because a rate on a handful of cases is not meaningful)
SELECT country_name,
       confirmed,
       deaths,
       case_fatality_rate_pct
FROM   vw_country_latest
WHERE  confirmed >= 10000
ORDER  BY case_fatality_rate_pct DESC
FETCH  FIRST 10 ROWS ONLY;

-- Q5. Which large-enough countries (1 million+ people) have the most cases per 100,000 residents?
SELECT country_name,
       population,
       confirmed,
       confirmed_per_100k,
       deaths_per_100k
FROM   vw_country_latest
WHERE  population >= 1000000
ORDER  BY confirmed_per_100k DESC
FETCH  FIRST 10 ROWS ONLY;

-- Q6. How do the WHO regions compare?
SELECT who_region, countries, confirmed, deaths, case_fatality_rate_pct, recovery_rate_pct,
       confirmed_per_100k, share_of_global_cases_pct
FROM   vw_who_region_summary
ORDER  BY confirmed DESC;

-- Q7. How do the continents compare on recovery and fatality? (one row per continent)
SELECT continent,
       COUNT(*)                                                             AS countries,
       SUM(confirmed)                                                       AS confirmed,
       ROUND(SUM(deaths)    * 100 / SUM(confirmed), 2)                      AS case_fatality_pct,
       ROUND(SUM(recovered) * 100 / SUM(confirmed), 2)                      AS recovery_pct
FROM   vw_country_latest
GROUP  BY continent
ORDER  BY SUM(confirmed) DESC;

-- =====================================================================================
-- SECTION B. How did it change over time?
-- =====================================================================================

-- Q8. Month-wise trend with month-on-month change in the DAILY AVERAGE of new cases.
--     (Daily averages are used because January and July are partial months.)
SELECT year_month,
       month_coverage,
       new_cases,
       new_deaths,
       avg_daily_new_cases,
       LAG(avg_daily_new_cases) OVER (ORDER BY year_month)                  AS prev_month_avg_daily,
       ROUND((avg_daily_new_cases - LAG(avg_daily_new_cases) OVER (ORDER BY year_month)) * 100
             / NULLIF(LAG(avg_daily_new_cases) OVER (ORDER BY year_month), 0), 1)  AS mom_change_pct,
       month_end_confirmed
FROM   vw_monthly_summary
ORDER  BY year_month;

-- Q9. Which 5 days had the highest 7-day average of new cases worldwide?
SELECT full_date, new_cases, new_cases_7d_avg, new_deaths_7d_avg
FROM   vw_global_daily
WHERE  new_cases_7d_avg IS NOT NULL
ORDER  BY new_cases_7d_avg DESC
FETCH  FIRST 5 ROWS ONLY;

-- Q10. Week-by-week growth of worldwide new cases (complete ISO weeks only: 7 days in the data)
WITH weekly AS (
  SELECT g.week_of_year,
         MIN(g.full_date)   AS week_start,
         SUM(g.new_cases)   AS new_cases,
         SUM(g.new_deaths)  AS new_deaths
  FROM   vw_global_daily g
  GROUP  BY g.week_of_year
  HAVING COUNT(*) = 7
)
SELECT week_of_year,
       week_start,
       new_cases,
       new_deaths,
       ROUND((new_cases - LAG(new_cases) OVER (ORDER BY week_of_year)) * 100
             / NULLIF(LAG(new_cases) OVER (ORDER BY week_of_year), 0), 1)  AS wow_change_pct
FROM   weekly
ORDER  BY week_of_year;

-- Q11. Which weekday reports the most / fewest new cases on average? (reveals reporting rhythm;
--      day 1 is excluded because it is only a baseline)
SELECT d.day_of_week,
       d.day_name,
       COUNT(*)                         AS days_observed,
       ROUND(AVG(g.new_cases), 0)       AS avg_new_cases,
       ROUND(AVG(g.new_deaths), 0)      AS avg_new_deaths
FROM   vw_global_daily g
JOIN   dim_date d ON d.date_id = g.date_id
WHERE  d.day_number > 1
GROUP  BY d.day_of_week, d.day_name
ORDER  BY d.day_of_week;

-- Q12. Which countries led the world at the end of each month? (top 5 by confirmed cases)
WITH month_end AS (
  SELECT year_month, MAX(date_id) AS last_date_id
  FROM   dim_date
  GROUP  BY year_month
),
ranked AS (
  SELECT m.year_month,
         c.country_name,
         c.confirmed,
         RANK() OVER (PARTITION BY m.year_month ORDER BY c.confirmed DESC) AS rank_in_month
  FROM   month_end m
  JOIN   vw_covid_country_daily c ON c.date_id = m.last_date_id
)
SELECT year_month, rank_in_month, country_name, confirmed
FROM   ranked
WHERE  rank_in_month <= 5
ORDER  BY year_month, rank_in_month;

-- =====================================================================================
-- SECTION C. Speed, peaks and hotspots
-- =====================================================================================

-- Q13. Which countries went from their first case to 10,000 cases fastest?
--      first_case_day = 1 means the country already had cases when the data begins,
--      so its true number of days is at least the value shown.
WITH milestones AS (
  SELECT f.location_id,
         MIN(CASE WHEN f.confirmed >= 1     THEN d.day_number END)  AS first_case_day,
         MIN(CASE WHEN f.confirmed >= 10000 THEN d.day_number END)  AS day_10k
  FROM   fact_covid_daily f
  JOIN   dim_date d ON d.date_id = f.date_id
  GROUP  BY f.location_id
)
SELECT l.country_name,
       m.first_case_day,
       m.day_10k,
       m.day_10k - m.first_case_day  AS days_to_10k_cases
FROM   milestones m
JOIN   dim_location l ON l.location_id = m.location_id
WHERE  m.day_10k IS NOT NULL
ORDER  BY days_to_10k_cases, l.country_name
FETCH  FIRST 10 ROWS ONLY;

-- Q14. Which countries had the biggest single-day jump in new cases, and when?
SELECT country_name, peak_date, peak_daily_cases
FROM   vw_country_peak
ORDER  BY peak_daily_cases DESC
FETCH  FIRST 10 ROWS ONLY;

-- Q15. Hotspots: where are new cases rising fastest? (last 14 days vs the 14 days before;
--      only countries with at least 1,000 cases in the earlier window, to avoid tiny bases)
SELECT country_name, who_region, cases_prev_14d, cases_last_14d, abs_change, growth_pct
FROM   vw_hotspots_14d
WHERE  cases_prev_14d >= 1000
ORDER  BY growth_pct DESC
FETCH  FIRST 10 ROWS ONLY;

-- =====================================================================================
-- SECTION D. Data quality
-- =====================================================================================

-- Q16. Where do the data corrections (negative daily changes) and negative Active values occur?
SELECT country_name,
       issue_type,
       COUNT(*)           AS occurrences,
       SUM(issue_value)   AS total_value
FROM   vw_data_quality_flags
GROUP  BY country_name, issue_type
ORDER  BY occurrences DESC, country_name
FETCH  FIRST 15 ROWS ONLY;
