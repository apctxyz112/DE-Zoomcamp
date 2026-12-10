"""
DAG 07: Setup MinIO Bucket and Snowflake Resources.
Replaces 07_gcp_setup.yaml:
- Creates MinIO bucket (raw data lake)
- Creates Snowflake Database, RAW & ANALYTICS schemas, and Named Internal Stage.
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta

from airflow.decorators import dag, task

from scripts.taxi_utils import ensure_minio_bucket, ensure_snowflake_resources

logger = logging.getLogger(__name__)


@dag(
    dag_id="07_minio_snowflake_setup",
    description="Create MinIO bucket and Snowflake database, schemas, and internal stage.",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    default_args={
        "owner": "zoomcamp",
        "retries": 1,
        "retry_delay": timedelta(seconds=30),
    },
    tags=["zoomcamp", "lesson-10", "minio", "snowflake"],
)
def minio_snowflake_setup_dag():
    @task
    def setup_minio() -> str:
        bucket = ensure_minio_bucket()
        logger.info("MinIO bucket verified: %s", bucket)
        return bucket

    @task
    def setup_snowflake() -> None:
        ensure_snowflake_resources()
        logger.info("Snowflake database, schemas, and internal stage verified.")

    [setup_minio(), setup_snowflake()]


minio_snowflake_setup_dag()
