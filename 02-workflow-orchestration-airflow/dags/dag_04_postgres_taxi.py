"""
DAG 04: Load NYC Taxi Data to Local PostgreSQL (Manual Trigger with Params).
Downloads CSV.gz -> Decompresses -> COPY into Staging -> MD5 unique_row_id -> MERGE.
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
    dag_id="04_postgres_taxi",
    description="Manual ETL pipeline loading Yellow or Green NYC Taxi CSV into local PostgreSQL.",
    start_date=datetime(2019, 1, 1),
    schedule=None,
    catchup=False,
    default_args={
        "owner": "zoomcamp",
        "retries": 2,
        "retry_delay": timedelta(minutes=1),
    },
    params={
        "taxi": Param("yellow", enum=["yellow", "green"], description="Taxi type"),
        "year": Param("2019", enum=["2019", "2020", "2021"], description="Dataset year"),
        "month": Param(
            "01",
            enum=["01", "02", "03", "04", "05", "06", "07", "08", "09", "10", "11", "12"],
            description="Dataset month",
        ),
    },
    tags=["zoomcamp", "lesson-07", "postgres"],
)
def postgres_taxi_dag():
    @task
    def extract(**context) -> str:
        params = context["params"]
        return download_and_extract_taxi_csv(
            taxi=params["taxi"],
            year=params["year"],
            month=params["month"],
        )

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
        logger.info("Cleaned up temporary file %s", csv_path)

    path = extract()
    merged = load_and_merge(path)
    merged >> cleanup(path)


postgres_taxi_dag()
