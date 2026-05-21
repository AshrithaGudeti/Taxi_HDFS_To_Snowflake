-- =============================================================
-- 06: COPY INTO - Load taxi_zone_lookup.csv from S3 stage
-- =============================================================

USE WAREHOUSE PRODUCT_WH;
USE DATABASE TAXI_DEMO_DB;
USE SCHEMA REFERENCE;

-- Truncate before reload to make this idempotent
TRUNCATE TABLE IF EXISTS TAXI_ZONE_LOOKUP;

COPY INTO TAXI_ZONE_LOOKUP (LOCATIONID, BOROUGH, ZONE, SERVICE_ZONE)
  FROM @TAXI_REF_STAGE/taxi_zone_lookup.csv
  FILE_FORMAT = CSV_FMT
  ON_ERROR = 'ABORT_STATEMENT';
