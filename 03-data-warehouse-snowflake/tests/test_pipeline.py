"""Automated tests for Module 03 (MinIO/dlt ingestion, DuckDB verify, Snowflake config, ML API)."""

from __future__ import annotations

import os
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from ml.serve_model import PredictRequest, TripFeatures, health, predict
from ml.train_tip_model import train_and_evaluate
from scripts.config import SnowflakeConfig
from scripts.ingest_dlt_minio import record_ingestion_with_dlt, transform_to_bronze_parquet
from scripts.local_verify import verify_local_parquet


def _create_sample_taxi_parquet(path: Path, rows: int = 50) -> Path:
    df = pd.DataFrame(
        {
            "VendorID": [1 if i % 2 == 0 else 2 for i in range(rows)],
            "tpep_pickup_datetime": pd.date_range("2024-01-01", periods=rows, freq="h"),
            "tpep_dropoff_datetime": pd.date_range("2024-01-01 00:15:00", periods=rows, freq="h"),
            "passenger_count": [1 + (i % 4) for i in range(rows)],
            "trip_distance": [1.5 + (i % 10) * 0.5 for i in range(rows)],
            "PULocationID": [100 + (i % 5) for i in range(rows)],
            "DOLocationID": [200 + (i % 7) for i in range(rows)],
            "payment_type": [1 if i % 3 != 0 else 2 for i in range(rows)],
            "fare_amount": [0.0 if i == 0 else 10.0 + (i % 15) for i in range(rows)],
            "tolls_amount": [0.0 if i % 5 != 0 else 6.55 for i in range(rows)],
            "tip_amount": [0.0 if i % 3 == 0 else 2.0 + (i % 5) * 0.5 for i in range(rows)],
        }
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.Table.from_pandas(df), path)
    return path


def test_snowflake_config_validation():
    bad_cfg = SnowflakeConfig(
        account="your_account_identifier",
        user="u",
        password="p",
        role="ACCOUNTADMIN",
        warehouse="COMPUTE_WH",
        database="NYC_TAXI_DB",
        schema_staging="STAGING",
        schema_core="CORE",
        schema_dw="DATA_WAREHOUSE",
        stage="TAXI_STAGE",
    )
    with pytest.raises(ValueError, match="SNOWFLAKE_ACCOUNT"):
        bad_cfg.validate()

    good_cfg = SnowflakeConfig(
        account="xy12345.ap-southeast-1",
        user="de_user",
        password="secret",
        role="ACCOUNTADMIN",
        warehouse="COMPUTE_WH",
        database="NYC_TAXI_DB",
        schema_staging="STAGING",
        schema_core="CORE",
        schema_dw="DATA_WAREHOUSE",
        stage="TAXI_STAGE",
    )
    good_cfg.validate()


def test_bronze_transform_dlt_and_local_verify(tmp_path: Path):
    raw_file = _create_sample_taxi_parquet(tmp_path / "raw" / "yellow_tripdata_2024-01.parquet", rows=40)
    bronze_file = tmp_path / "bronze" / "yellow_tripdata_2024-01.parquet"

    meta = transform_to_bronze_parquet(raw_file, bronze_file)
    assert bronze_file.exists()
    assert meta["row_count"] == 40

    bronze_tbl = pq.read_table(bronze_file)
    assert "_source_file" in bronze_tbl.column_names
    assert "_ingested_at_utc" in bronze_tbl.column_names

    meta["dataset"] = "yellow"
    meta["year"] = "2024"
    meta["month"] = "01"
    record_ingestion_with_dlt([meta], tmp_path)
    assert (tmp_path / "dlt_pipelines" / "ingestion_manifest.duckdb").exists()

    glob_path = str(tmp_path / "raw" / "*.parquet").replace("\\", "/")
    metrics = verify_local_parquet(glob_path)
    assert metrics["total_rows"] == 40
    assert metrics["distinct_pu_location_id"] == 5
    assert metrics["zero_fare_rows"] == 1
    assert metrics["distinct_vendor_id"] == 2


def test_ml_train_and_fastapi_serve(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    parquet_file = _create_sample_taxi_parquet(tmp_path / "yellow.parquet", rows=60)
    df = pq.read_table(parquet_file).to_pandas()
    df = df[df["fare_amount"] != 0].copy()

    model_dir = tmp_path / "models"
    _, report = train_and_evaluate(df, model_dir)
    assert (model_dir / "tip_model.joblib").exists()
    assert (model_dir / "tip_model_metrics.json").exists()
    assert report["rows_used"] == len(df)

    monkeypatch.setenv("ML_MODEL_DIR", str(model_dir))

    health_resp = health()
    assert health_resp["status"] == "ok"
    assert health_resp["model_ready"] is True

    pred_resp = predict(
        PredictRequest(
            instances=[
                TripFeatures(
                    passenger_count=1,
                    trip_distance=3.5,
                    PULocationID="101",
                    DOLocationID="202",
                    payment_type="1",
                    fare_amount=15.0,
                    tolls_amount=0.0,
                )
            ]
        )
    )
    preds = pred_resp["predictions"]
    assert len(preds) == 1
    assert isinstance(preds[0], float)
