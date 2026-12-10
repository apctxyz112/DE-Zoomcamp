"""
DAG 06: Verify Environment Configuration (MinIO & Snowflake).
Replaces Kestra KV Store setup (06_gcp_kv.yaml) by validating .env variables
and testing connectivity to MinIO and Snowflake.
"""

from __future__ import annotations

import logging
import os
from datetime import datetime

from airflow.decorators import dag, task

from scripts.taxi_utils import get_minio_client, get_snowflake_connection

logger = logging.getLogger(__name__)


@dag(
    dag_id="06_env_and_connections_check",
    description="Validate MinIO and Snowflake environment variables and connectivity.",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    tags=["zoomcamp", "lesson-10", "setup"],
)
def env_and_connections_check_dag():
    @task
    def check_env_vars() -> dict:
        required_vars = [
            "MINIO_ENDPOINT",
            "MINIO_BUCKET",
            "SNOWFLAKE_ACCOUNT",
            "SNOWFLAKE_USER",
            "SNOWFLAKE_WAREHOUSE",
            "SNOWFLAKE_DATABASE",
            "SNOWFLAKE_SCHEMA",
        ]
        summary = {var: os.getenv(var, "NOT_SET") for var in required_vars}
        logger.info("Environment config (non-secret): %s", summary)
        return summary

    @task
    def test_minio_connection() -> bool:
        client = get_minio_client()
        buckets = [b.name for b in client.list_buckets()]
        logger.info("Connected to MinIO! Existing buckets: %s", buckets)
        return True

    @task
    def test_snowflake_connection() -> str:
        with get_snowflake_connection(use_namespace=False) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT CURRENT_USER(), CURRENT_ROLE(), CURRENT_WAREHOUSE();")
                row = cur.fetchone()
                logger.info("Connected to Snowflake! User/Role/WH: %s", row)
                return str(row)

    check_env_vars() >> [test_minio_connection(), test_snowflake_connection()]


env_and_connections_check_dag()
