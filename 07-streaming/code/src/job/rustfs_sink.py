"""Capture the Kafka event log as append-only JSON files in RustFS."""

import argparse
import re

from pyflink.datastream import StreamExecutionEnvironment
from pyflink.table import EnvironmentSettings, StreamTableEnvironment


def run(bucket: str, run_label: str) -> None:
    if not re.fullmatch(r"[a-z0-9][a-z0-9.-]{1,61}[a-z0-9]", bucket):
        raise ValueError("Provide an S3 bucket name with 3–63 lowercase characters.")
    if not re.fullmatch(r"[A-Za-z0-9_-]+", run_label):
        raise ValueError("Run label may contain letters, digits, underscores and hyphens.")

    env = StreamExecutionEnvironment.get_execution_environment()
    env.set_parallelism(1)
    env.enable_checkpointing(10_000)
    table_env = StreamTableEnvironment.create(env, EnvironmentSettings.in_streaming_mode())

    columns = """
        pickup_location_id INT,
        dropoff_location_id INT,
        trip_distance DOUBLE,
        total_amount DOUBLE,
        pickup_epoch_ms BIGINT
    """
    table_env.execute_sql("""
        CREATE TABLE rides (
            PULocationID INT,
            DOLocationID INT,
            trip_distance DOUBLE,
            total_amount DOUBLE,
            tpep_pickup_datetime BIGINT
        ) WITH (
            'connector' = 'kafka',
            'properties.bootstrap.servers' = 'kafka:29092',
            'properties.group.id' = 'zoomcamp-rustfs-capture',
            'topic' = 'rides',
            'scan.startup.mode' = 'earliest-offset',
            'format' = 'json'
        )
    """)
    table_env.execute_sql(f"""
        CREATE TABLE rustfs_events ({columns}) WITH (
            'connector' = 'filesystem',
            'path' = 's3://{bucket}/raw/stream/rides/{run_label}/',
            'format' = 'json',
            'sink.rolling-policy.rollover-interval' = '15 s',
            'sink.rolling-policy.check-interval' = '5 s'
        )
    """)
    table_env.execute_sql("""
        INSERT INTO rustfs_events
        SELECT PULocationID, DOLocationID, trip_distance, total_amount, tpep_pickup_datetime
        FROM rides
    """).wait()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bucket", default="nyc-taxi-lake")
    parser.add_argument("--run-label", required=True)
    args = parser.parse_args()
    run(args.bucket, args.run_label)
