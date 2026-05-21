# Architecture

## System Overview

This project implements a two-path data ingestion pipeline into Snowflake, with a Streamlit dashboard as the presentation layer.

```
┌──────────────────────────────────────────────────────────────────┐
│                        DATA SOURCES                              │
│                                                                  │
│  ┌─────────────┐                    ┌──────────────────────┐     │
│  │    HDFS     │                    │      AWS S3          │     │
│  │  (Parquet)  │                    │  taxi_zone_lookup    │     │
│  └──────┬──────┘                    └──────────┬───────────┘     │
│         │                                      │                 │
└─────────┼──────────────────────────────────────┼─────────────────┘
          │                                      │
          ▼                                      ▼
┌──────────────────┐              ┌──────────────────────────┐
│   PySpark Job    │              │   Snowflake External     │
│  (Spark-SF       │              │   Stage + Storage        │
│   Connector)     │              │   Integration            │
└────────┬─────────┘              └────────────┬─────────────┘
         │                                     │
         ▼                                     ▼
┌──────────────────────────────────────────────────────────────────┐
│                      SNOWFLAKE                                   │
│                   TAXI_DEMO_DB                                   │
│                                                                  │
│  ┌─────────────────────────┐  ┌────────────────────────────┐    │
│  │   ANALYTICS Schema      │  │   REFERENCE Schema         │    │
│  │                         │  │                            │    │
│  │  TAXI_HOURLY_SUMMARY    │  │  TAXI_ZONE_LOOKUP          │    │
│  │  TAXI_PAYMENT_SUMMARY   │  │                            │    │
│  │                         │  └────────────────────────────┘    │
│  │  V_DAILY_TRIP_SUMMARY   │                                    │
│  │  V_HOURLY_DEMAND        │                                    │
│  │  V_PAYMENT_BREAKDOWN    │                                    │
│  │  V_ZONE_LOOKUP          │                                    │
│  │  V_BOROUGH_ZONE_COUNTS  │                                    │
│  └─────────────────────────┘                                    │
│                                                                  │
└──────────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
                ┌──────────────────────┐
                │  Streamlit Dashboard │
                │  (Snowpark Python)   │
                └──────────────────────┘
```

## Component Details

### Path 1: HDFS to Snowflake (PySpark)

- **Source**: HDFS Parquet files at `/data/curated/`
- **Engine**: PySpark with the Snowflake Spark connector
- **Auth**: Key-pair authentication (PKCS8 private key)
- **Target**: `ANALYTICS.TAXI_HOURLY_SUMMARY` and `ANALYTICS.TAXI_PAYMENT_SUMMARY`
- **Mode**: Overwrite (full refresh)

### Path 2: S3 to Snowflake (External Stage)

- **Source**: CSV on S3 at `s3://ashritha-snowflake-products-us-east-2-2026/Taxi_Zone_lookup_raw/`
- **Integration**: `TAXI_S3_INT` storage integration with IAM role trust
- **Stage**: `REFERENCE.TAXI_REF_STAGE` with `CSV_FMT` file format
- **Load**: `COPY INTO` with truncate-before-load for idempotency
- **Target**: `REFERENCE.TAXI_ZONE_LOOKUP`

### Presentation Layer

- **Framework**: Streamlit with Snowpark Python connector
- **Auth**: Password-based (via environment variables)
- **Views**: 5 analytical views in the ANALYTICS schema serve as the query layer
- **Pages**: Hourly Summary, Payment Summary, Taxi Zone Lookup

## Schema Design

Two schemas keep concerns separated:

| Schema | Purpose | Load Method |
|--------|---------|-------------|
| `ANALYTICS` | Trip summary data + views | PySpark (Spark connector) |
| `REFERENCE` | Lookup/reference tables | S3 external stage (COPY INTO) |

Views in ANALYTICS can query across schemas (e.g., `V_ZONE_LOOKUP` reads from `REFERENCE.TAXI_ZONE_LOOKUP`).

## Security

- Snowflake key-pair auth for the Spark pipeline (no password in transit)
- Storage integration for S3 (IAM role trust, no access keys stored in Snowflake)
- Environment variables for all credentials (`.env` excluded via `.gitignore`)
