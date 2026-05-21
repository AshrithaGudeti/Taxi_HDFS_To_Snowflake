# Pipeline Flow

Step-by-step execution guide for the NYC Taxi data pipeline.

## Phase 1: Snowflake Object Setup

Run these SQL scripts in Snowflake (Snowsight worksheet or SnowSQL) in order.

### Step 1: Create Database & Schemas
```
sql/01_create_database_schema.sql
```
- Uses existing `TAXI_DEMO_DB`
- Creates `ANALYTICS` schema (if not exists)
- Creates `REFERENCE` schema (new)

### Step 2: Create Summary Tables
```
sql/02_create_summary_tables.sql
```
- `ANALYTICS.TAXI_HOURLY_SUMMARY` -- hourly trip aggregations
- `ANALYTICS.TAXI_PAYMENT_SUMMARY` -- payment type breakdown

### Step 3: Create Reference Table
```
sql/03_create_reference_tables.sql
```
- `REFERENCE.TAXI_ZONE_LOOKUP` -- 265 NYC taxi zones

### Step 4: Create S3 Storage Integration
```
sql/04_create_s3_integration.sql
```
- Creates `TAXI_S3_INT` integration
- Requires ACCOUNTADMIN role
- **Action needed**: Replace `<your_aws_role_arn>` with your actual IAM role ARN
- **After running**: Execute `DESC INTEGRATION TAXI_S3_INT` and update your AWS IAM trust policy with the returned `STORAGE_AWS_IAM_USER_ARN` and `STORAGE_AWS_EXTERNAL_ID`

### Step 5: Create External Stage
```
sql/05_create_external_stage.sql
```
- Creates `CSV_FMT` file format (header skip, quoted fields)
- Creates `TAXI_REF_STAGE` pointing to the S3 CSV path
- **Verify**: Run `LIST @TAXI_REF_STAGE;` to confirm file visibility

### Step 6: Load Zone Lookup Data
```
sql/06_copy_zone_lookup.sql
```
- Truncates target table (idempotent reload)
- `COPY INTO` from the external stage
- Loads 265 rows from `taxi_zone_lookup.csv`

## Phase 2: HDFS Data Load (PySpark)

### Step 7: Load Summary Data from HDFS
```bash
# Set environment variables
source .env

# Run PySpark job
./run_load.sh
```
- Reads Parquet files from HDFS
- Writes to `ANALYTICS.TAXI_HOURLY_SUMMARY` and `ANALYTICS.TAXI_PAYMENT_SUMMARY`
- Uses key-pair authentication with the Snowflake Spark connector

## Phase 3: Views & Validation

### Step 8: Create Analytical Views
```
sql/07_create_views.sql
```
Creates 5 views used by the Streamlit dashboard:
| View | Purpose |
|------|---------|
| `V_DAILY_TRIP_SUMMARY` | Daily aggregation of trips, revenue, avg fare |
| `V_HOURLY_DEMAND` | Hourly granularity for heatmap/detail |
| `V_PAYMENT_BREAKDOWN` | Payment types with percentage shares |
| `V_ZONE_LOOKUP` | Flat zone reference (cross-schema) |
| `V_BOROUGH_ZONE_COUNTS` | Zone count per borough with service zones |

### Step 9: Run Validation Queries
```
sql/08_validation_queries.sql
```
- Row counts across all three tables
- Date range check on hourly data
- Revenue cross-check (hourly vs. payment totals)
- Zone completeness and null checks
- Sample rows from each table

## Phase 4: Dashboard

### Step 10: Launch Streamlit
```bash
pip install -r requirements.txt
streamlit run streamlit_app/app.py
```
Three pages:
1. **Hourly Summary** -- KPIs, daily trend bar chart, revenue line chart, hourly detail table
2. **Payment Summary** -- Trip count and revenue bar charts by payment type
3. **Taxi Zone Lookup** -- Borough zone counts, filterable zone directory

## Execution Order Summary

```
01_create_database_schema.sql
02_create_summary_tables.sql
03_create_reference_tables.sql
04_create_s3_integration.sql    <-- replace ARN, then DESC to get trust policy values
05_create_external_stage.sql    <-- verify with LIST @TAXI_REF_STAGE
06_copy_zone_lookup.sql
    ↕ (HDFS load via run_load.sh can run in parallel)
07_create_views.sql
08_validation_queries.sql
streamlit run streamlit_app/app.py
```
