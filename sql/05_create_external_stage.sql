-- =============================================================
-- 05: External Stage + File Format (REFERENCE schema)
-- Points to the S3 path containing taxi_zone_lookup.csv
-- =============================================================

USE WAREHOUSE PRODUCT_WH;
USE DATABASE TAXI_DEMO_DB;
USE SCHEMA REFERENCE;

CREATE FILE FORMAT IF NOT EXISTS CSV_FMT
  TYPE = 'CSV'
  FIELD_OPTIONALLY_ENCLOSED_BY = '"'
  SKIP_HEADER = 1
  NULL_IF = ('', 'NULL');

CREATE OR REPLACE STAGE TAXI_REF_STAGE
  URL = 's3://ashritha-snowflake-products-us-east-2-2026/Taxi_Zone_lookup_raw/'
  STORAGE_INTEGRATION = TAXI_S3_INT
  FILE_FORMAT = CSV_FMT;

-- Verify the stage can list the file:
-- LIST @TAXI_REF_STAGE;
