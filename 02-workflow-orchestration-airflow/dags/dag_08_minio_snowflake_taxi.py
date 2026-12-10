"""
DAG 08: ELT Pipeline — NYC Taxi CSV -> MinIO (Data Lake) -> Snowflake Internal Stage -> Snowflake.
Replaces 08_gcp_taxi.yaml.
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta
from pathlib import Path

from airflow.decorators import dag, task
from airflow.models.param import Param

from scripts.taxi_utils import (
    build_taxi_filename,
    download_and_extract_taxi_csv,
    load_minio_object_to_snowflake,
    upload_file_to_minio,
)

logger = logging.getLogger(__name__)


@dag(
    dag_id="08_minio_snowflake_taxi",
    description="Manual ELT: NYC Taxi CSV -> MinIO -> Snowflake Internal Stage -> Snowflake MERGE.",
    start_date=datetime(2019, 1, 1),
    schedule=None,
    catchup=False,
    default_args={
        "owner": "zoomcamp",
        "retries": 2,
        "retry_delay": timedelta(minutes=1),
    },
    params={
        "taxi": Param("green", enum=["yellow", "green"], description="Taxi type"),
        "year": Param("2019", enum=["2019", "2020", "2021"], description="Dataset year"),
        "month": Param(
            "01",
            enum=["01", "02", "03", "04", "05", "06", "07", "08", "09", "10", "11", "12"],
            description="Dataset month",
        ),
    },
    tags=["zoomcamp", "lesson-11", "minio", "snowflake"],
)
def minio_snowflake_taxi_dag():
    @task
    def extract(**context) -> str:
        params = context["params"]
        return download_and_extract_taxi_csv(
            taxi=params["taxi"],
            year=params["year"],
            month=params["month"],
        )

    @task
    def upload_to_minio(csv_path: str, **context) -> str:
        params = context["params"]
        filename = build_taxi_filename(params["taxi"], params["year"], params["month"])
        object_name = f"{params['taxi']}/{params['year']}/{filename}"
        upload_file_to_minio(local_path=csv_path, object_name=object_name)
        return object_name

    @task
    def cleanup_local_csv(csv_path: str) -> None:
        path = Path(csv_path)
        path.unlink(missing_ok=True)
        if path.parent.exists():
            path.parent.rmdir()
        logger.info("Removed local temp CSV: %s", csv_path)

    @task
    def load_to_snowflake(object_name: str, **context) -> None:
        params = context["params"]
        load_minio_object_to_snowflake(
            object_name=object_name,
            taxi=params["taxi"],
            year=params["year"],
            month=params["month"],
        )

    csv_file = extract()
    minio_obj = upload_to_minio(csv_file)
    minio_obj >> cleanup_local_csv(csv_file)
    load_to_snowflake(minio_obj)


minio_snowflake_taxi_dag()
