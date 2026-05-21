-- =============================================================
-- 04: S3 Storage Integration
-- Grants Snowflake access to the S3 bucket
-- Run with ACCOUNTADMIN role
-- =============================================================

USE ROLE ACCOUNTADMIN;

CREATE STORAGE INTEGRATION IF NOT EXISTS TAXI_S3_INT
  TYPE = EXTERNAL_STAGE
  STORAGE_PROVIDER = 'S3'
  ENABLED = TRUE
  STORAGE_AWS_ROLE_ARN = 'arn:aws:iam::102700623274:role/TaxiSnowflakeS3Role'
  STORAGE_ALLOWED_LOCATIONS = ('s3://ashritha-snowflake-products-us-east-2-2026/Taxi_Zone_lookup_raw/');

-- After creating the integration, run this to get the AWS IAM values
-- needed to configure the trust policy on your S3 bucket:
--
--   DESC INTEGRATION TAXI_S3_INT;
--
-- Copy STORAGE_AWS_IAM_USER_ARN and STORAGE_AWS_EXTERNAL_ID
-- into your AWS IAM role trust policy.

GRANT USAGE ON INTEGRATION TAXI_S3_INT TO ROLE ACCOUNTADMIN;
