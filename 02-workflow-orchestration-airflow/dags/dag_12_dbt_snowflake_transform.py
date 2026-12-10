"""
DAG 12: dbt Transformation on Snowflake.
Runs dbt debug -> dbt run -> dbt test for Staging views and Mart tables.
"""

from __future__ import annotations

from datetime import datetime, timedelta

from airflow.decorators import dag
from airflow.operators.bash import BashOperator

DBT_PROJECT_DIR = "/opt/airflow/dbt_project"


@dag(
    dag_id="12_dbt_snowflake_transform",
    description="Run dbt models (Staging + Marts) and data tests on Snowflake.",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    default_args={
        "owner": "zoomcamp",
        "retries": 1,
        "retry_delay": timedelta(minutes=1),
    },
    tags=["zoomcamp", "dbt", "snowflake"],
)
def dbt_snowflake_transform_dag():
    dbt_debug = BashOperator(
        task_id="dbt_debug",
        bash_command=f"cd {DBT_PROJECT_DIR} && dbt debug --profiles-dir {DBT_PROJECT_DIR}",
    )

    dbt_run = BashOperator(
        task_id="dbt_run",
        bash_command=f"cd {DBT_PROJECT_DIR} && dbt run --profiles-dir {DBT_PROJECT_DIR}",
    )

    dbt_test = BashOperator(
        task_id="dbt_test",
        bash_command=f"cd {DBT_PROJECT_DIR} && dbt test --profiles-dir {DBT_PROJECT_DIR}",
    )

    dbt_debug >> dbt_run >> dbt_test


dbt_snowflake_transform_dag()
