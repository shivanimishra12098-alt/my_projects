// =====================================================================================
// Power Query (M) for covid_dashboard.pbix  |  Home > Transform data > Advanced Editor
// Create ONE parameter and THREE queries. Paste each block into its own blank query.
// Written to standard Power Query patterns; not executed in Power BI Desktop here.
// =====================================================================================

// ---- Parameter: DataFolder  (Home > Manage parameters > New; Type = Text) ----------------
// Example value:  C:\Projects\COVID-Disease-Trend-Analysis\dataset\star_schema


// ---- Query 1: dim_date --------------------------------------------------------------------
let
    Source   = Csv.Document(File.Contents(DataFolder & "\dim_date.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed    = Table.TransformColumnTypes(Promoted, {
        {"date_id", Int64.Type}, {"full_date", type date}, {"year_num", Int64.Type}, {"quarter_num", Int64.Type},
        {"month_num", Int64.Type}, {"month_name", type text}, {"year_month", type text}, {"week_of_year", Int64.Type},
        {"day_of_month", Int64.Type}, {"day_of_week", Int64.Type}, {"day_name", type text},
        {"is_weekend", Int64.Type}, {"day_number", Int64.Type}}, "en-US")
in
    Typed


// ---- Query 2: dim_location ----------------------------------------------------------------
let
    Source   = Csv.Document(File.Contents(DataFolder & "\dim_location.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed    = Table.TransformColumnTypes(Promoted, {
        {"location_id", Int64.Type}, {"country_name", type text}, {"source_country_name", type text}, {"iso3", type text},
        {"continent", type text}, {"who_region", type text}, {"population", Int64.Type},
        {"latitude", type number}, {"longitude", type number}}, "en-US")
in
    Typed


// ---- Query 3: fact_covid_daily ------------------------------------------------------------
let
    Source   = Csv.Document(File.Contents(DataFolder & "\fact_covid_daily.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed    = Table.TransformColumnTypes(Promoted, {
        {"date_id", Int64.Type}, {"location_id", Int64.Type}, {"confirmed", Int64.Type}, {"deaths", Int64.Type},
        {"recovered", Int64.Type}, {"active", Int64.Type}, {"daily_new_cases", Int64.Type}, {"daily_new_deaths", Int64.Type},
        {"daily_new_recovered", Int64.Type}, {"source_new_cases", Int64.Type}, {"source_new_deaths", Int64.Type},
        {"source_new_recovered", Int64.Type}, {"negative_correction_flag", Int64.Type}, {"negative_active_flag", Int64.Type}}, "en-US")
in
    Typed


// ---- ALTERNATIVE: read straight from Oracle instead of CSV --------------------------------
// Get data > Database > Oracle database. Server: localhost:1521/XEPDB1  (use your service name).
// Pick the three tables FACT_COVID_DAILY, DIM_DATE, DIM_LOCATION (or the views, see README_powerbi.md).
// Power BI needs the Oracle client (ODAC) installed. Column names are upper case in Oracle; the DAX file uses lower case,
// so if you use Oracle, rename columns to lower case (Transform > Format > lowercase on the column names step).
