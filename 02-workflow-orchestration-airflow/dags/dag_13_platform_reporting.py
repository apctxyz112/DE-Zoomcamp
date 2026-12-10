"""Module 5: publish reporting marts after loading both NYC Taxi datasets."""

import pendulum
from airflow.decorators import dag
from airflow.models.param import Param
from airflow.operators.trigger_dagrun import TriggerDagRunOperator


@dag(
    dag_id="13_platform_reporting",
    start_date=pendulum.datetime(2020, 1, 1, tz="UTC"),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    params={
        "year": Param("2020", enum=["2019", "2020", "2021"]),
        "month": Param("01", type="string", pattern=r"^(0[1-9]|1[0-2])$"),
    },
    tags=["zoomcamp", "platform"],
)
def platform_reporting():
    green = TriggerDagRunOperator(
        task_id="load_green_month",
        trigger_dag_id="08_minio_snowflake_taxi",
        trigger_run_id="platform_green__{{ run_id }}",
        conf={"taxi": "green", "year": "{{ params.year }}", "month": "{{ params.month }}"},
        wait_for_completion=True,
        deferrable=False,
    )
    yellow = TriggerDagRunOperator(
        task_id="load_yellow_month",
        trigger_dag_id="08_minio_snowflake_taxi",
        trigger_run_id="platform_yellow__{{ run_id }}",
        conf={"taxi": "yellow", "year": "{{ params.year }}", "month": "{{ params.month }}"},
        wait_for_completion=True,
        deferrable=False,
    )
    report = TriggerDagRunOperator(
        task_id="publish_reporting_marts",
        trigger_dag_id="12_dbt_snowflake_transform",
        trigger_run_id="platform_reporting__{{ run_id }}",
        wait_for_completion=True,
        deferrable=False,
    )
    green >> yellow >> report


platform_reporting()
