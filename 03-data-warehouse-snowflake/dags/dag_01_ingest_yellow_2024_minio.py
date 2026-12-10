"""
DAG 01: Ingest Yellow Taxi 2024-01..06 Parquet into MinIO (Raw / Bronze / Parquet) with dlt audit.
Replaces: 03-data-warehouse/load_yellow_taxi_data.py & DLT_upload_to_GCP.ipynb
"""

from __future__ import annotations

from datetime import datetime, timedelta

from airflow.decorators import dag, task

from scripts.config import get_taxi_months, get_taxi_year
from scripts.ingest_dlt_minio import run_ingestion


@dag(
    dag_id="01_ingest_yellow_2024_minio",
    description="Download NYC Yellow Taxi 2024 Parquet files, normalize to Bronze, and upload to MinIO.",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    default_args={
        "owner": "zoomcamp",
        "retries": 2,
        "retry_delay": timedelta(minutes=1),
    },
    tags=["zoomcamp", "module-03", "minio", "dlt"],
)
def ingest_yellow_2024_minio_dag():
    @task
    def ingest_to_minio() -> dict:
        year = get_taxi_year()
        months = get_taxi_months()
        results = run_ingestion(dataset="yellow", year=year, months=months, skip_minio=False)
        return {
            "files_ingested": len(results),
            "total_rows": sum(r["row_count"] for r in results),
        }

    ingest_to_minio()


ingest_yellow_2024_minio_dag()
