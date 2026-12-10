"""
DAG 05: Scheduled & Backfill NYC Taxi Pipeline to Local PostgreSQL.
Uses Airflow logical_date (data_interval_start) to determine year/month dynamically.
Supports Airflow CLI backfill for historical months (e.g., Green Taxi 2019).
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta
from pathlib import Path

from airflow.decorators import dag, task
from airflow.models.param import Param

from scripts.taxi_utils import download_and_extract_taxi_csv, load_csv_to_postgres

logger = logging.getLogger(__name__)


@dag(
    dag_id="05_postgres_taxi_scheduled",
    description="Monthly scheduled & backfillable ETL pipeline for local PostgreSQL.",
    start_date=datetime(2019, 1, 1),
    end_date=datetime(2020, 12, 31),
    schedule="0 9 1 * *",  # Monthly on the 1st at 09:00 UTC
    catchup=False,  # Set to False so unpausing doesn't trigger all history at once; use CLI backfill
    max_active_runs=1,
    default_args={
        "owner": "zoomcamp",
        "retries": 2,
        "retry_delay": timedelta(minutes=2),
    },
    params={
        "taxi": Param("green", enum=["yellow", "green"], description="Taxi type to process"),
    },
    tags=["zoomcamp", "lesson-08", "postgres", "backfill"],
)
def postgres_taxi_scheduled_dag():
    @task
    def extract(**context) -> str:
        logical_date = context["logical_date"]
        year = logical_date.strftime("%Y")
        month = logical_date.strftime("%m")
        taxi = context["params"]["taxi"]
        logger.info("Extracting %s taxi data for %s-%s", taxi, year, month)
        return download_and_extract_taxi_csv(taxi=taxi, year=year, month=month)

    @task
    def load_and_merge(csv_path: str, **context) -> int:
        taxi = context["params"]["taxi"]
        return load_csv_to_postgres(csv_path=csv_path, taxi=taxi)

    @task
    def cleanup(csv_path: str) -> None:
        Path(csv_path).unlink(missing_ok=True)
        logger.info("Removed temporary file %s", csv_path)

    path = extract()
    merged = load_and_merge(path)
    merged >> cleanup(path)


postgres_taxi_scheduled_dag()
