-- =============================================================
-- 02: Summary Tables (ANALYTICS schema)
-- These tables are loaded from HDFS via Spark connector
-- =============================================================

USE WAREHOUSE PRODUCT_WH;
USE DATABASE TAXI_DEMO_DB;
USE SCHEMA ANALYTICS;

CREATE TABLE IF NOT EXISTS TAXI_HOURLY_SUMMARY (
    PICKUP_DATE       DATE,
    PICKUP_HOUR       NUMBER,
    TRIP_COUNT        NUMBER,
    TOTAL_REVENUE     FLOAT,
    AVG_TRIP_DISTANCE FLOAT,
    AVG_TRIP_MINUTES  FLOAT,
    AVG_TIP_AMOUNT    FLOAT
);

CREATE TABLE IF NOT EXISTS TAXI_PAYMENT_SUMMARY (
    PAYMENT_TYPE_LABEL STRING,
    TRIP_COUNT         NUMBER,
    TOTAL_REVENUE      FLOAT
);
