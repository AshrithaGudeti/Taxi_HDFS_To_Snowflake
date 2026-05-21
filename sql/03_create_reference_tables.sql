-- =============================================================
-- 03: Reference Tables (REFERENCE schema)
-- Taxi zone lookup loaded from S3 via external stage
-- =============================================================

USE WAREHOUSE PRODUCT_WH;
USE DATABASE TAXI_DEMO_DB;
USE SCHEMA REFERENCE;

CREATE TABLE IF NOT EXISTS TAXI_ZONE_LOOKUP (
    LOCATIONID   NUMBER,
    BOROUGH      STRING,
    ZONE         STRING,
    SERVICE_ZONE STRING
);
