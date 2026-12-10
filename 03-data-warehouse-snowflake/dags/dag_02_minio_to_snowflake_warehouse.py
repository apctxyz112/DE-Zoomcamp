"""
DAG 02: Load MinIO Parquet into Snowflake STAGING -> CORE -> DATA_WAREHOUSE (Clustered)
and run Module 03 homework verification queries.
"""

from __future__ import annotations

from datetime import datetime, timedelta

from airflow.decorators import dag, task

from scripts.config import get_taxi_year
from scripts.load_snowflake import (
    build_warehouse_layers,
    ensure_snowflake_resources,
    get_snowflake_connection,
    stage_minio_parquet_to_snowflake,
)


@dag(
    dag_id="02_minio_to_snowflake_warehouse",
    description="Stage MinIO Parquet into Snowflake and build STAGING, CORE, and clustered DATA_WAREHOUSE tables.",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    default_args={
        "owner": "zoomcamp",
        "retries": 1,
        "retry_delay": timedelta(seconds=30),
    },
    tags=["zoomcamp", "module-03", "snowflake", "data-warehouse"],
)
def minio_to_snowflake_warehouse_dag():
    @task
    def setup_and_stage() -> list[str]:
        year = get_taxi_year()
        conn = get_snowflake_connection()
        try:
            ensure_snowflake_resources(conn)
            return stage_minio_parquet_to_snowflake(conn, dataset="yellow", year=year)
        finally:
            conn.close()

    @task
    def build_and_verify(staged_files: list[str]) -> dict:
        year = get_taxi_year()
        conn = get_snowflake_connection()
        try:
            metrics = build_warehouse_layers(conn, dataset="yellow", year=year)
            metrics["staged_files_count"] = len(staged_files)
            return metrics
        finally:
            conn.close()

    staged = setup_and_stage()
    build_and_verify(staged)


minio_to_snowflake_warehouse_dag()
