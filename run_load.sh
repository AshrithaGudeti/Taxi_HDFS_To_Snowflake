#!/usr/bin/env bash
set -e

set -a
source .env
set +a

spark-submit \
  --packages net.snowflake:spark-snowflake_2.13:3.1.1,net.snowflake:snowflake-jdbc:3.13.30 \
  hdfs_to_snowflake.py