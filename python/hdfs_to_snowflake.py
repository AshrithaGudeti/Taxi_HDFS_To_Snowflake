import os
import re
from pyspark.sql import SparkSession
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend

SNOWFLAKE_SOURCE_NAME = "net.snowflake.spark.snowflake"

required = [
    "SF_URL",
    "SF_USER",
    "SF_DATABASE",
    "SF_SCHEMA",
    "SF_WAREHOUSE",
    "SF_ROLE",
    "PRIVATE_KEY_PATH",
]

missing = [k for k in required if not os.environ.get(k)]
if missing:
    raise RuntimeError(
        f"Missing required environment variables: {', '.join(missing)}"
    )

private_key_path = os.environ["PRIVATE_KEY_PATH"]

with open(private_key_path, "rb") as key_file:
    p_key = serialization.load_pem_private_key(
        key_file.read(),
        password=None,
        backend=default_backend()
    )

pkb = p_key.private_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PrivateFormat.PKCS8,
    encryption_algorithm=serialization.NoEncryption()
)

pkb = pkb.decode("utf-8")
pkb = re.sub(r"-*(BEGIN|END) PRIVATE KEY-*\n", "", pkb).replace("\n", "")

spark = SparkSession.builder.appName("hdfs-to-snowflake").getOrCreate()

sf_options = {
    "sfURL": os.environ["SF_URL"],
    "sfUser": os.environ["SF_USER"],
    "sfDatabase": os.environ["SF_DATABASE"],
    "sfSchema": os.environ["SF_SCHEMA"],
    "sfWarehouse": os.environ["SF_WAREHOUSE"],
    "sfRole": os.environ["SF_ROLE"],
    "pem_private_key": pkb,
}

hourly_df = spark.read.parquet(
    "hdfs://localhost:9000/data/curated/taxi_hourly_summary"
)

payment_df = spark.read.parquet(
    "hdfs://localhost:9000/data/curated/taxi_payment_summary"
)

print("Hourly rows:", hourly_df.count())
print("Payment rows:", payment_df.count())

hourly_df.write.format(SNOWFLAKE_SOURCE_NAME) \
    .options(**sf_options) \
    .option("dbtable", "TAXI_DEMO_DB.ANALYTICS.TAXI_HOURLY_SUMMARY") \
    .mode("overwrite") \
    .save()

payment_df.write.format(SNOWFLAKE_SOURCE_NAME) \
    .options(**sf_options) \
    .option("dbtable", "TAXI_DEMO_DB.ANALYTICS.TAXI_PAYMENT_SUMMARY") \
    .mode("overwrite") \
    .save()

print("Load completed.")
spark.stop()