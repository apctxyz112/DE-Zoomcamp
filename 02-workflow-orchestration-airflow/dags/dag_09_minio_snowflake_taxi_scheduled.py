"""
DAG 09: Scheduled & Backfillable ELT Pipeline (MinIO -> Snowflake -> dbt).
Replaces 09_gcp_taxi_scheduled.yaml.
Uses data_interval_start to process monthly datasets and triggers dbt transformation.
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta
from pathlib import Path

from airflow.decorators import dag, task
from airflow.timetables.interval import CronDataIntervalTimetable
from airflow.models.param import Param
from airflow.operators.trigger_dagrun import TriggerDagRunOperator

from scripts.taxi_utils import (
    build_taxi_filename,
    download_and_extract_taxi_csv,
    load_minio_object_to_snowflake,
    upload_file_to_minio,
)

logger = logging.getLogger(__name__)


def build_taxi_dag(dag_id: str, taxi_type: str, hour: int):
    @dag(
        dag_id=dag_id,
        description="Scheduled & backfillable ELT: NYC Taxi -> MinIO -> Snowflake -> Trigger dbt.",
        start_date=datetime(2019, 1, 1),
        end_date=datetime(2020, 12, 31),
        schedule=CronDataIntervalTimetable(f"0 {hour} 1 * *", timezone="UTC"),
        catchup=False,
        max_active_runs=1,
        default_args={
            "owner": "zoomcamp",
            "retries": 2,
            "retry_delay": timedelta(minutes=2),
        },
        params={
            "taxi": Param(taxi_type, enum=["yellow", "green"], description="Taxi type"),
        },
        tags=["zoomcamp", "lesson-12", "minio", "snowflake", "backfill"],
    )
    def workflow():
        @task
        def extract(**context) -> str:
            logical_date = context["data_interval_start"]
            year = logical_date.strftime("%Y")
            month = logical_date.strftime("%m")
            taxi = context["params"]["taxi"]
            return download_and_extract_taxi_csv(taxi=taxi, year=year, month=month)

        @task
        def upload_to_minio(csv_path: str, **context) -> str:
            logical_date = context["data_interval_start"]
            year = logical_date.strftime("%Y")
            month = logical_date.strftime("%m")
            taxi = context["params"]["taxi"]
            filename = build_taxi_filename(taxi, year, month)
            object_name = f"{taxi}/{year}/{filename}"
            upload_file_to_minio(local_path=csv_path, object_name=object_name)
            return object_name

        @task
        def cleanup_local_csv(csv_path: str) -> None:
            path = Path(csv_path)
            path.unlink(missing_ok=True)
            if path.parent.exists():
                path.parent.rmdir()

        @task
        def load_to_snowflake(object_name: str, **context) -> None:
            logical_date = context["data_interval_start"]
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
            trigger_run_id="dbt__{{ dag.dag_id }}__{{ run_id }}",
            skip_when_already_exists=True,
            wait_for_completion=False,
        )

        csv_file = extract()
        minio_obj = upload_to_minio(csv_file)
        minio_obj >> cleanup_local_csv(csv_file)
        load_to_snowflake(minio_obj) >> trigger_dbt


    return workflow()


green_dag = build_taxi_dag("09_minio_snowflake_taxi_scheduled", "green", 9)
yellow_dag = build_taxi_dag("09_minio_snowflake_taxi_scheduled_yellow", "yellow", 10)
