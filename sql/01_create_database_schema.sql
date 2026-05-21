-- =============================================================
-- 01: Database & Schema Setup
-- Uses existing TAXI_DEMO_DB; creates new REFERENCE schema
-- =============================================================

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE PRODUCT_WH;

-- Database already exists (created during initial HDFS load)
CREATE DATABASE IF NOT EXISTS TAXI_DEMO_DB;

-- Existing schema for summary tables
CREATE SCHEMA IF NOT EXISTS TAXI_DEMO_DB.ANALYTICS;

-- New schema for reference/lookup data
CREATE SCHEMA IF NOT EXISTS TAXI_DEMO_DB.REFERENCE;
