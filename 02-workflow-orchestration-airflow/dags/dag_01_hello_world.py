"""
DAG 01: Hello World — Demonstrates core Apache Airflow concepts:
- DAG, Tasks, Dependencies (>>)
- Params (Inputs), XCom (Outputs), Variables/Jinja templating
- Schedule, max_active_runs (Concurrency), and default_args (Retries)
"""

from __future__ import annotations

import logging
import time
from datetime import datetime, timedelta

from airflow.decorators import dag, task
from airflow.models.param import Param

logger = logging.getLogger(__name__)


@dag(
    dag_id="01_hello_world",
    description="Introductory Airflow DAG demonstrating params, XCom, sleep, and scheduling.",
    start_date=datetime(2024, 1, 1),
    schedule="0 10 * * *",  # Daily at 10:00 UTC (paused by default)
    catchup=False,
    max_active_runs=2,  # Equivalent to Kestra concurrency limit: 2
    default_args={
        "owner": "zoomcamp",
        "retries": 1,
        "retry_delay": timedelta(minutes=1),
    },
    params={
        "name": Param("Will", type="string", description="Name used in greeting messages"),
    },
    tags=["zoomcamp", "lesson-04", "basics"],
)
def hello_world_dag():
    @task
    def hello_message(**context) -> str:
        name = context["params"]["name"]
        welcome = f"Hello, {name}!"
        logger.info(welcome)
        return welcome

    @task
    def generate_output() -> str:
        msg = "I was generated during this workflow."
        return msg

    @task
    def sleep_task() -> None:
        logger.info("Sleeping for 5 seconds...")
        time.sleep(5)

    @task
    def log_output(generated_msg: str) -> None:
        logger.info("This is an output from XCom: %s", generated_msg)

    @task
    def goodbye_message(**context) -> None:
        name = context["params"]["name"]
        logger.info("Goodbye, %s!", name)

    welcome = hello_message()
    output_val = generate_output()
    sleep = sleep_task()
    logged = log_output(output_val)
    bye = goodbye_message()

    welcome >> output_val >> sleep >> logged >> bye


hello_world_dag()
