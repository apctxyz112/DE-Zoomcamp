"""Build a reproducible taxi aggregate over one batch or one stream capture in RustFS."""

import argparse
import os

from pyspark.sql import SparkSession, functions as F
from pyspark.sql.types import (
    DoubleType,
    IntegerType,
    LongType,
    StructField,
    StructType,
)


STREAM_SCHEMA = StructType([
    StructField("pickup_location_id", IntegerType()),
    StructField("dropoff_location_id", IntegerType()),
    StructField("trip_distance", DoubleType()),
    StructField("total_amount", DoubleType()),
    StructField("pickup_epoch_ms", LongType()),
])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="An s3a:// source object or capture prefix")
    parser.add_argument("--output", required=True, help="A distinct, versioned s3a:// output prefix")
    parser.add_argument("--source-format", choices=("parquet", "json"), default="parquet")
    args = parser.parse_args()

    source = args.input.rstrip("/")
    output = args.output.rstrip("/")
    if not source.startswith("s3a://") or not output.startswith("s3a://"):
        parser.error("Both paths must use s3a://.")
    if source == output or source.startswith(output + "/") or output.startswith(source + "/"):
        parser.error("Input and output must use distinct, non-overlapping prefixes.")

    spark = (
        SparkSession.builder.appName("zoomcamp-rustfs")
        .config("spark.sql.session.timeZone", "UTC")
        .config("spark.hadoop.fs.s3a.endpoint", os.getenv("S3_ENDPOINT_URL", "http://localhost:19000"))
        .config("spark.hadoop.fs.s3a.endpoint.region", "us-east-1")
        .config("spark.hadoop.fs.s3a.path.style.access", "true")
        .config("spark.hadoop.fs.s3a.connection.ssl.enabled", "false")
        .config(
            "spark.hadoop.fs.s3a.aws.credentials.provider",
            "com.amazonaws.auth.EnvironmentVariableCredentialsProvider",
        )
        .getOrCreate()
    )
    try:
        if args.source_format == "json":
            rows = spark.read.schema(STREAM_SCHEMA).json(source).select(
                "pickup_location_id",
                F.to_date(F.timestamp_millis("pickup_epoch_ms")).alias("pickup_date"),
                F.col("total_amount").cast("decimal(18, 2)").alias("total_amount"),
            )
        else:
            rows = spark.read.parquet(source).select(
                F.col("PULocationID").cast("int").alias("pickup_location_id"),
                F.to_date("tpep_pickup_datetime").alias("pickup_date"),
                F.col("total_amount").cast("decimal(18, 2)").alias("total_amount"),
            )
        report = (
            rows.filter(F.col("pickup_date").isNotNull() & F.col("pickup_location_id").isNotNull())
            .groupBy("pickup_date", "pickup_location_id")
            .agg(F.count("*").alias("trip_count"), F.sum("total_amount").alias("total_amount"))
        )
        report.write.mode("errorifexists").parquet(output)
        spark.read.parquet(output).orderBy("pickup_date", "pickup_location_id").show(10)
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
