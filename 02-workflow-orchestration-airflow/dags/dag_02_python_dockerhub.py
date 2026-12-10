"""
DAG 02: Orchestrate Python Code — Fetches Docker Hub pull count for apache/airflow
and passes the result via XCom to a downstream logging task.
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta

import requests
from airflow.decorators import dag, task
from airflow.models.param import Param

logger = logging.getLogger(__name__)


@dag(
    dag_id="02_python_dockerhub",
    description="Execute Python code to query Docker Hub API and pass outputs via XCom.",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    default_args={
        "owner": "zoomcamp",
        "retries": 2,
        "retry_delay": timedelta(seconds=30),
    },
    params={
        "image_name": Param(
            "apache/airflow",
            type="string",
            description="Docker Hub repository name (e.g. apache/airflow)",
        ),
    },
    tags=["zoomcamp", "lesson-05", "python"],
)
def python_dockerhub_dag():
    @task
    def collect_stats(**context) -> dict:
        image_name = context["params"]["image_name"]
        url = f"https://hub.docker.com/v2/repositories/{image_name}/"
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        data = response.json()
        downloads = data.get("pull_count", "Not available")
        logger.info("Image %s pull_count: %s", image_name, downloads)
        return {"image": image_name, "downloads": downloads}

    @task
    def report_stats(stats: dict) -> None:
        logger.info(
            "Docker Hub stats -> Image: %s | Total Pulls: %s",
            stats["image"],
            stats["downloads"],
        )

    report_stats(collect_stats())


python_dockerhub_dag()
