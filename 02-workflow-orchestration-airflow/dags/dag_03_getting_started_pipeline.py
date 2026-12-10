"""
DAG 03: Getting Started Pipeline
Extract JSON from REST API -> Transform with Python -> Query with DuckDB.
"""

from __future__ import annotations

import json
import logging
import os
from datetime import datetime, timedelta
from pathlib import Path

import duckdb
import requests
from airflow.decorators import dag, task
from airflow.models.param import Param

logger = logging.getLogger(__name__)

DATA_DIR = Path("/opt/airflow/data/getting_started")


@dag(
    dag_id="03_getting_started_pipeline",
    description="REST API Extract -> Python Transform -> DuckDB Analytical Query.",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    default_args={
        "owner": "zoomcamp",
        "retries": 2,
        "retry_delay": timedelta(seconds=30),
    },
    params={
        "columns_to_keep": Param(
            ["brand", "price"],
            type="array",
            items={"type": "string"},
            allOf=[{"contains": {"const": "brand"}}, {"contains": {"const": "price"}}],
            description="Columns to retain from dummyjson products payload",
        ),
    },
    tags=["zoomcamp", "lesson-06", "duckdb"],
)
def getting_started_pipeline_dag():
    @task
    def extract() -> str:
        os.makedirs(DATA_DIR, exist_ok=True)
        raw_path = DATA_DIR / "raw_products.json"
        resp = requests.get("https://dummyjson.com/products", timeout=30)
        resp.raise_for_status()
        raw_path.write_text(resp.text, encoding="utf-8")
        logger.info("Extracted raw JSON to %s", raw_path)
        return str(raw_path)

    @task
    def transform(raw_path: str, **context) -> str:
        columns_to_keep = context["params"]["columns_to_keep"]
        data = json.loads(Path(raw_path).read_text(encoding="utf-8"))

        filtered_data = [
            {col: product.get(col) for col in columns_to_keep}
            for product in data.get("products", [])
        ]

        out_path = DATA_DIR / "products.json"
        out_path.write_text(json.dumps(filtered_data, indent=4), encoding="utf-8")
        logger.info("Transformed %d products -> %s", len(filtered_data), out_path)
        return str(out_path)

    @task
    def query_with_duckdb(products_path: str) -> list:
        con = duckdb.connect(database=":memory:")
        results = con.execute(
            """
            SELECT brand, ROUND(AVG(price), 2) AS avg_price
            FROM read_json_auto(?)
            WHERE brand IS NOT NULL
            GROUP BY brand
            ORDER BY avg_price DESC;
            """,
            [products_path],
        ).fetchall()
        con.close()

        for brand, avg_price in results:
            logger.info("Brand: %-20s | Avg Price: %s", brand, avg_price)
        return [{"brand": r[0], "avg_price": float(r[1])} for r in results]

    raw_file = extract()
    transformed_file = transform(raw_file)
    query_with_duckdb(transformed_file)


getting_started_pipeline_dag()
