"""
DAG 09: Scheduled & Backfillable ELT Pipeline (MinIO -> Snowflake -> dbt).
Replaces 09_gcp_taxi_scheduled.yaml.
Uses logical_date to process monthly datasets and triggers dbt transformation.
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta
from pathlib import Path

from airflow.decorators import dag, task
from airflow.models.param import Param
from airflow.operators.trigger_dagrun import TriggerDagRunOperator

from scripts.taxi_utils import (
    build_taxi_filename,
    download_and_extract_taxi_csv,
    load_minio_object_to_snowflake,
    upload_file_to_minio,
)

logger = logging.getLogger(__name__)


@dag(
    dag_id="09_minio_snowflake_taxi_scheduled",
    description="Scheduled & backfillable ELT: NYC Taxi -> MinIO -> Snowflake -> Trigger dbt.",
    start_date=datetime(2019, 1, 1),
    end_date=datetime(2020, 12, 31),
    schedule="0 9 1 * *",  # Monthly on the 1st at 09:00 UTC
    catchup=False,
    max_active_runs=2,
    default_args={
        "owner": "zoomcamp",
        "retries": 2,
        "retry_delay": timedelta(minutes=2),
    },
    params={
        "taxi": Param("green", enum=["yellow", "green"], description="Taxi type"),
    },
    tags=["zoomcamp", "lesson-12", "minio", "snowflake", "backfill"],
)
def minio_snowflake_taxi_scheduled_dag():
    @task
    def extract(**context) -> str:
        logical_date = context["logical_date"]
        year = logical_date.strftime("%Y")
        month = logical_date.strftime("%m")
        taxi = context["params"]["taxi"]
        return download_and_extract_taxi_csv(taxi=taxi, year=year, month=month)

    @task
    def upload_to_minio(csv_path: str, **context) -> str:
        logical_date = context["logical_date"]
        year = logical_date.strftime("%Y")
        month = logical_date.strftime("%m")
        taxi = context["params"]["taxi"]
        filename = build_taxi_filename(taxi, year, month)
        object_name = f"{taxi}/{year}/{filename}"
        upload_file_to_minio(local_path=csv_path, object_name=object_name)
        return object_name

    @task
    def cleanup_local_csv(csv_path: str) -> None:
        Path(csv_path).unlink(missing_ok=True)

    @task
    def load_to_snowflake(object_name: str, **context) -> None:
        logical_date = context["logical_date"]
        year = logical_date.strftime("%Y")
        month = logical_date.strftime("%m")
        taxi = context["params"]["taxi"]
        load_minio_object_to_snowflake(
            object_name=object_name,
            taxi=taxi,
            year=year,
            month=month,
        )

    trigger_dbt = TriggerDagRunOperator(
        task_id="trigger_dbt_transform",
        trigger_dag_id="12_dbt_snowflake_transform",
        wait_for_completion=False,
    )

    csv_file = extract()
    minio_obj = upload_to_minio(csv_file)
    minio_obj >> cleanup_local_csv(csv_file)
    load_to_snowflake(minio_obj) >> trigger_dbt


minio_snowflake_taxi_scheduled_dag()
