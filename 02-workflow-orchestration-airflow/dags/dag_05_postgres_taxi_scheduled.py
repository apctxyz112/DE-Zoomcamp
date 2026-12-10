"""
DAG 05: Scheduled & Backfill NYC Taxi Pipeline to Local PostgreSQL.
Uses Airflow data_interval_start to determine year/month dynamically.
Supports Airflow CLI backfill for historical months (e.g., Green Taxi 2019).
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta
from pathlib import Path

from airflow.decorators import dag, task
from airflow.timetables.interval import CronDataIntervalTimetable
from airflow.models.param import Param

from scripts.taxi_utils import download_and_extract_taxi_csv, load_csv_to_postgres

logger = logging.getLogger(__name__)


def build_taxi_dag(dag_id: str, taxi_type: str, hour: int):
    @dag(
        dag_id=dag_id,
        description="Monthly scheduled & backfillable ETL pipeline for local PostgreSQL.",
        start_date=datetime(2019, 1, 1),
        end_date=datetime(2020, 12, 31),
        schedule=CronDataIntervalTimetable(f"0 {hour} 1 * *", timezone="UTC"),
        catchup=False,  # Set to False so unpausing doesn't trigger all history at once; use CLI backfill
        max_active_runs=1,
        default_args={
            "owner": "zoomcamp",
            "retries": 2,
            "retry_delay": timedelta(minutes=2),
        },
        params={
            "taxi": Param(taxi_type, enum=["yellow", "green"], description="Taxi type to process"),
        },
        tags=["zoomcamp", "lesson-08", "postgres", "backfill"],
    )
    def workflow():
        @task
        def extract(**context) -> str:
            logical_date = context["data_interval_start"]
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
            path = Path(csv_path)
            path.unlink(missing_ok=True)
            if path.parent.exists():
                path.parent.rmdir()
            logger.info("Removed temporary file %s", csv_path)

        path = extract()
        merged = load_and_merge(path)
        merged >> cleanup(path)


    return workflow()


green_dag = build_taxi_dag("05_postgres_taxi_scheduled", "green", 9)
yellow_dag = build_taxi_dag("05_postgres_taxi_scheduled_yellow", "yellow", 10)
