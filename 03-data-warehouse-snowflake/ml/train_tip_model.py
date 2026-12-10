"""
Train linear regression tip prediction models (equivalent to 03-data-warehouse/big_query_ml.sql).
Supports reading training data from:
  - local Parquet (data/raw/yellow_2024/*.parquet)
  - MinIO Parquet
  - Snowflake DATA_WAREHOUSE table (via .env credentials)
"""

from __future__ import annotations

import argparse
import json
import logging
import os
from pathlib import Path
from typing import Dict, Tuple

import duckdb
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from scripts.config import MODULE_DIR, get_snowflake_config

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

NUMERIC_FEATURES = ["passenger_count", "trip_distance", "fare_amount", "tolls_amount"]
CATEGORICAL_FEATURES = ["PULocationID", "DOLocationID", "payment_type"]
TARGET_COL = "tip_amount"


def load_training_dataframe(source: str = "local", sample_limit: int = 200_000) -> pd.DataFrame:
    """Load Yellow Taxi features matching big_query_ml.sql (fare_amount != 0, tip_amount IS NOT NULL)."""
    if source == "snowflake":
        import snowflake.connector

        cfg = get_snowflake_config()
        cfg.validate()
        conn = snowflake.connector.connect(
            account=cfg.account,
            user=cfg.user,
            password=cfg.password,
            role=cfg.role,
            warehouse=cfg.warehouse,
            database=cfg.database,
            schema=cfg.schema_dw,
        )
        try:
            query = f"""
                SELECT
                    "passenger_count",
                    "trip_distance",
                    CAST("PULocationID" AS VARCHAR) AS "PULocationID",
                    CAST("DOLocationID" AS VARCHAR) AS "DOLocationID",
                    CAST("payment_type" AS VARCHAR) AS "payment_type",
                    "fare_amount",
                    "tolls_amount",
                    "tip_amount"
                FROM {cfg.database}.{cfg.schema_dw}.yellow_tripdata_2024_clustered
                WHERE "fare_amount" != 0 AND "tip_amount" IS NOT NULL
                LIMIT {int(sample_limit)}
            """
            return pd.read_sql(query, conn)
        finally:
            conn.close()

    parquet_glob = str(MODULE_DIR / "data" / "raw" / "yellow_2024" / "*.parquet").replace("\\", "/")
    con = duckdb.connect(database=":memory:")
    query = f"""
        SELECT
            passenger_count,
            trip_distance,
            CAST(PULocationID AS VARCHAR) AS PULocationID,
            CAST(DOLocationID AS VARCHAR) AS DOLocationID,
            CAST(payment_type AS VARCHAR) AS payment_type,
            fare_amount,
            tolls_amount,
            tip_amount
        FROM read_parquet('{parquet_glob}')
        WHERE fare_amount != 0 AND tip_amount IS NOT NULL
        LIMIT {int(sample_limit)}
    """
    return con.execute(query).df()


def build_preprocessor() -> ColumnTransformer:
    return ColumnTransformer(
        transformers=[
            ("num", SimpleImputer(strategy="median"), NUMERIC_FEATURES),
            (
                "cat",
                OneHotEncoder(handle_unknown="ignore", sparse_output=True),
                CATEGORICAL_FEATURES,
            ),
        ]
    )


def train_and_evaluate(
    df: pd.DataFrame, model_dir: Path
) -> Tuple[Pipeline, Dict[str, object]]:
    """Train baseline LinearRegression and tuned Ridge regression, returning the best pipeline."""
    X = df[NUMERIC_FEATURES + CATEGORICAL_FEATURES].copy()
    for col in CATEGORICAL_FEATURES:
        X[col] = X[col].astype(str)
    y = df[TARGET_COL].astype(float)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # 1. Baseline model (mirrors CREATE MODEL tip_model OPTIONS(model_type='linear_reg'))
    baseline = Pipeline([("prep", build_preprocessor()), ("reg", LinearRegression())])
    baseline.fit(X_train, y_train)
    base_pred = baseline.predict(X_test)
    base_metrics = {
        "mae": float(mean_absolute_error(y_test, base_pred)),
        "rmse": float(np.sqrt(mean_squared_error(y_test, base_pred))),
        "r2": float(r2_score(y_test, base_pred)),
    }

    # 2. Hyperparameter tuning (mirrors tip_hyperparam_model with l2_reg candidates)
    ridge_pipe = Pipeline([("prep", build_preprocessor()), ("reg", Ridge(solver="lsqr"))])
    search = GridSearchCV(
        ridge_pipe,
        param_grid={"reg__alpha": [0.01, 0.1, 1.0, 10.0]},
        cv=3,
        scoring="neg_root_mean_squared_error",
    )
    search.fit(X_train, y_train)
    best_model = search.best_estimator_
    tuned_pred = best_model.predict(X_test)
    tuned_metrics = {
        "best_alpha": float(search.best_params_["reg__alpha"]),
        "mae": float(mean_absolute_error(y_test, tuned_pred)),
        "rmse": float(np.sqrt(mean_squared_error(y_test, tuned_pred))),
        "r2": float(r2_score(y_test, tuned_pred)),
    }

    model_dir.mkdir(parents=True, exist_ok=True)
    model_path = model_dir / "tip_model.joblib"
    metrics_path = model_dir / "tip_model_metrics.json"
    joblib.dump(best_model, model_path)

    report = {
        "rows_used": len(df),
        "baseline_linear_reg": base_metrics,
        "tuned_ridge_reg": tuned_metrics,
        "model_path": str(model_path),
    }
    metrics_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    logger.info("Saved tip_model to %s | Tuned RMSE=%.4f, R2=%.4f", model_path, tuned_metrics["rmse"], tuned_metrics["r2"])
    return best_model, report


def main() -> None:
    parser = argparse.ArgumentParser(description="Train NYC Taxi tip_amount model (BigQuery ML replacement)")
    parser.add_argument("--source", default="local", choices=["local", "snowflake"])
    parser.add_argument("--sample-limit", type=int, default=200_000)
    args = parser.parse_args()

    model_dir = Path(os.getenv("ML_MODEL_DIR", str(MODULE_DIR / "models")))
    df = load_training_dataframe(source=args.source, sample_limit=args.sample_limit)
    train_and_evaluate(df, model_dir)


if __name__ == "__main__":
    main()
