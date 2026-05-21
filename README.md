# NYC Taxi Data Pipeline: HDFS to Snowflake

End-to-end data pipeline that extracts NYC taxi trip data from HDFS, transforms it with PySpark, loads it into Snowflake, and visualizes it with Streamlit.

## Architecture

```
HDFS (Parquet) --> PySpark --> Snowflake (ANALYTICS schema)
S3 (CSV)       --> External Stage --> Snowflake (REFERENCE schema)
Snowflake Views --> Streamlit Dashboard
```

## Project Structure

```
taxi_hdfs_to_snowflake/
├── sql/
│   ├── 01_create_database_schema.sql   # Database & schema setup
│   ├── 02_create_summary_tables.sql    # Hourly & payment summary tables
│   ├── 03_create_reference_tables.sql  # Taxi zone lookup table
│   ├── 04_create_s3_integration.sql    # S3 storage integration
│   ├── 05_create_external_stage.sql    # External stage + file format
│   ├── 06_copy_zone_lookup.sql         # COPY INTO from S3
│   ├── 07_create_views.sql             # Analytical views for Streamlit
│   └── 08_validation_queries.sql       # Data validation queries
├── streamlit_app/
│   └── app.py                          # Dashboard application
├── python/
│   ├── hdfs_to_snowflake.py            # PySpark load script
│   ├── taxi_transform.py               # Transformation logic
│   └── export_summaries_csv.py         # CSV export utility
├── scripts/
│   ├── run_hdfs_transform.ps1          # PowerShell: HDFS transform
│   ├── run_snowflake_load.ps1          # PowerShell: Snowflake load
│   └── validate_project.ps1            # PowerShell: validation
├── docs/
│   ├── architecture.md                 # Architecture details
│   └── pipeline_flow.md                # Step-by-step pipeline flow
├── hdfs_to_snowflake.py                # Main PySpark entry point
├── run_load.sh                         # Bash wrapper for spark-submit
├── taxi_zone_lookup.csv                # Raw zone lookup data
├── requirements.txt                    # Python dependencies
├── .env.example                        # Environment variable template
└── .gitignore
```

## Snowflake Objects

| Object | Schema | Description |
|--------|--------|-------------|
| `TAXI_HOURLY_SUMMARY` | ANALYTICS | Hourly trip counts, revenue, distance, duration, tips |
| `TAXI_PAYMENT_SUMMARY` | ANALYTICS | Trip counts and revenue by payment type |
| `TAXI_ZONE_LOOKUP` | REFERENCE | 265 NYC taxi zones with borough and service zone |
| `TAXI_S3_INT` | -- | Storage integration for S3 bucket access |
| `TAXI_REF_STAGE` | REFERENCE | External stage pointing to S3 CSV location |
| `V_DAILY_TRIP_SUMMARY` | ANALYTICS | Daily aggregation from hourly data |
| `V_HOURLY_DEMAND` | ANALYTICS | Hourly demand for heatmap visualization |
| `V_PAYMENT_BREAKDOWN` | ANALYTICS | Payment types with percentage breakdown |
| `V_ZONE_LOOKUP` | ANALYTICS | Zone reference view |
| `V_BOROUGH_ZONE_COUNTS` | ANALYTICS | Zone count per borough |

## Prerequisites

- Snowflake account with ACCOUNTADMIN role
- AWS S3 bucket with taxi_zone_lookup.csv uploaded
- HDFS cluster with curated Parquet files (for initial load)
- Python 3.8+ with dependencies from `requirements.txt`

## Quick Start

### 1. Set up environment

```bash
cp .env.example .env
# Edit .env with your Snowflake credentials
```

### 2. Run SQL scripts in order

Execute scripts `sql/01` through `sql/08` in Snowflake (Snowsight or SnowSQL).

Note: In `sql/04_create_s3_integration.sql`, replace `<your_aws_role_arn>` with your actual AWS IAM role ARN before running.

### 3. Load HDFS data (if applicable)

```bash
./run_load.sh
```

### 4. Run Streamlit dashboard

```bash
streamlit run streamlit_app/app.py
```

## Data Sources

| Source | Format | Target |
|--------|--------|--------|
| HDFS `/data/curated/taxi_hourly_summary` | Parquet | `ANALYTICS.TAXI_HOURLY_SUMMARY` |
| HDFS `/data/curated/taxi_payment_summary` | Parquet | `ANALYTICS.TAXI_PAYMENT_SUMMARY` |
| S3 `s3://ashritha-snowflake-products-us-east-2-2026/Taxi_Zone_lookup_raw/` | CSV | `REFERENCE.TAXI_ZONE_LOOKUP` |

## Tech Stack

- **Compute**: Apache Spark (PySpark) for HDFS extraction
- **Storage**: HDFS (raw/curated), AWS S3 (reference data)
- **Data Warehouse**: Snowflake
- **Visualization**: Streamlit
- **Auth**: Key-pair authentication (Spark connector), password auth (Streamlit)
