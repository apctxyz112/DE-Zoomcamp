"""
DAG 03: Train & evaluate tip_amount regression model (replaces BigQuery ML).
Reads from Snowflake DATA_WAREHOUSE if SNOWFLAKE_SOURCE=snowflake, otherwise local Parquet.
"""

from __future__ import annotations

import os
from datetime import datetime, timedelta
from pathlib import Path

from airflow.decorators import dag, task

from ml.train_tip_model import load_training_dataframe, train_and_evaluate
from scripts.config import MODULE_DIR


@dag(
    dag_id="03_train_tip_model",
    description="Train LinearRegression and tuned Ridge tip_amount models (BigQuery ML replacement).",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    default_args={
        "owner": "zoomcamp",
        "retries": 1,
        "retry_delay": timedelta(seconds=30),
    },
    tags=["zoomcamp", "module-03", "ml"],
)
def train_tip_model_dag():
    @task
    def train_model() -> dict:
        source = os.getenv("ML_TRAINING_SOURCE", "local")
        model_dir = Path(os.getenv("ML_MODEL_DIR", str(MODULE_DIR / "models")))
        df = load_training_dataframe(source=source, sample_limit=200_000)
        _, report = train_and_evaluate(df, model_dir)
        return report

    train_model()


train_tip_model_dag()
