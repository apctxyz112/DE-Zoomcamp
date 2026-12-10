"""
Load NYC Taxi Parquet files from RustFS into Snowflake across three layers:
  - STAGING: Raw Parquet loaded via Named Internal Stage + COPY INTO
  - CORE: Non-clustered analytical table (baseline for pruning comparison)
  - DATA_WAREHOUSE: Clustered table (CLUSTER BY (DATE(tpep_pickup_datetime), VendorID))

All Snowflake credentials are read from environment variables (.env).
"""

from __future__ import annotations

import argparse
import logging
import tempfile
from pathlib import Path
from typing import Dict, List

import snowflake.connector
from cryptography.hazmat.primitives import serialization

from scripts.config import get_minio_config, get_snowflake_config
from scripts.ingest_dlt_minio import get_minio_client

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def get_snowflake_connection():
    cfg = get_snowflake_config()
    cfg.validate()
    credentials = {"password": cfg.password}
    if cfg.private_key_path:
        passphrase = cfg.private_key_passphrase
        key = serialization.load_pem_private_key(
            Path(cfg.private_key_path).read_bytes(),
            password=passphrase.encode() if passphrase else None,
        )
        credentials = {
            "authenticator": "SNOWFLAKE_JWT",
            "private_key": key.private_bytes(
                serialization.Encoding.DER,
                serialization.PrivateFormat.PKCS8,
                serialization.NoEncryption(),
            ),
        }
    return snowflake.connector.connect(
        account=cfg.account,
        user=cfg.user,
        role=cfg.role,
        warehouse=cfg.warehouse,
        **credentials,
    )


def ensure_snowflake_resources(conn) -> None:
    cfg = get_snowflake_config()
    with conn.cursor() as cur:
        cur.execute(f"CREATE DATABASE IF NOT EXISTS {cfg.database}")
        cur.execute(f"USE DATABASE {cfg.database}")
        cur.execute(f"CREATE SCHEMA IF NOT EXISTS {cfg.schema_staging}")
        cur.execute(f"CREATE SCHEMA IF NOT EXISTS {cfg.schema_core}")
        cur.execute(f"CREATE SCHEMA IF NOT EXISTS {cfg.schema_dw}")
        cur.execute(
            f"""
            CREATE FILE FORMAT IF NOT EXISTS {cfg.schema_staging}.PARQUET_FORMAT
            TYPE = 'PARQUET'
            COMPRESSION = 'SNAPPY'
            """
        )
        cur.execute(
            f"""
            CREATE STAGE IF NOT EXISTS {cfg.schema_staging}.{cfg.stage}
            FILE_FORMAT = {cfg.schema_staging}.PARQUET_FORMAT
            """
        )
    logger.info(
        "Snowflake resources verified: %s (%s, %s, %s)",
        cfg.database,
        cfg.schema_staging,
        cfg.schema_core,
        cfg.schema_dw,
    )


def stage_minio_parquet_to_snowflake(conn, dataset: str = "yellow", year: str = "2024") -> List[str]:
    """Download Parquet objects from RustFS parquet/{dataset}_{year}/ and PUT to Snowflake stage."""
    minio_cfg = get_minio_config()
    sf_cfg = get_snowflake_config()
    minio_client = get_minio_client()

    prefix = f"parquet/{dataset}_{year}/"
    objects = [
        obj.object_name
        for obj in minio_client.list_objects(minio_cfg.bucket, prefix=prefix, recursive=True)
        if obj.object_name.endswith(".parquet")
    ]
    if not objects:
        raise FileNotFoundError(f"No parquet files found in RustFS at s3://{minio_cfg.bucket}/{prefix}")

    uploaded_files: List[str] = []
    with tempfile.TemporaryDirectory() as tmpdir:
        with conn.cursor() as cur:
            cur.execute(f"USE DATABASE {sf_cfg.database}")
            cur.execute(f"USE SCHEMA {sf_cfg.schema_staging}")
            for obj_key in objects:
                local_file = Path(tmpdir) / Path(obj_key).name
                minio_client.fget_object(minio_cfg.bucket, obj_key, str(local_file))
                put_uri = local_file.as_uri()
                cur.execute(
                    f"PUT '{put_uri}' @{sf_cfg.schema_staging}.{sf_cfg.stage}/{dataset}_{year}/ "
                    "AUTO_COMPRESS=FALSE OVERWRITE=TRUE"
                )
                uploaded_files.append(local_file.name)
                logger.info("Staged %s into @%s.%s", local_file.name, sf_cfg.schema_staging, sf_cfg.stage)

    return uploaded_files


def build_warehouse_layers(conn, dataset: str = "yellow", year: str = "2024") -> Dict[str, object]:
    """
    Create STAGING (COPY INTO from Parquet), CORE (non-clustered), and DATA_WAREHOUSE (clustered) tables,
    then run homework verification queries.
    """
    cfg = get_snowflake_config()
    table_name = f"{dataset}_tripdata_{year}"
    staging_tbl = f"{cfg.database}.{cfg.schema_staging}.{table_name}"
    core_tbl = f"{cfg.database}.{cfg.schema_core}.{table_name}_non_clustered"
    dw_tbl = f"{cfg.database}.{cfg.schema_dw}.{table_name}_clustered"
    stage_path = f"@{cfg.database}.{cfg.schema_staging}.{cfg.stage}/{dataset}_{year}/"

    pickup_col = "tpep_pickup_datetime" if dataset == "yellow" else "lpep_pickup_datetime"

    with conn.cursor() as cur:
        cur.execute(f"USE DATABASE {cfg.database}")
        cur.execute(f"USE WAREHOUSE {cfg.warehouse}")

        # 1. STAGING: Infer schema from Parquet and COPY INTO
        cur.execute(
            f"""
            CREATE OR REPLACE TABLE {staging_tbl}
            USING TEMPLATE (
                SELECT ARRAY_AGG(OBJECT_CONSTRUCT(*))
                FROM TABLE(
                    INFER_SCHEMA(
                        LOCATION => '{stage_path}',
                        FILE_FORMAT => '{cfg.database}.{cfg.schema_staging}.PARQUET_FORMAT'
                    )
                )
            )
            """
        )
        cur.execute(
            f"""
            COPY INTO {staging_tbl}
            FROM '{stage_path}'
            FILE_FORMAT = (FORMAT_NAME = '{cfg.database}.{cfg.schema_staging}.PARQUET_FORMAT')
            MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE
            FORCE = TRUE
            """
        )

        # 2. CORE: Non-clustered baseline table
        cur.execute(f"CREATE OR REPLACE TABLE {core_tbl} AS SELECT * FROM {staging_tbl}")

        # 3. DATA_WAREHOUSE: Clustered table (equivalent to BigQuery PARTITION BY + CLUSTER BY)
        if dataset in ("yellow", "green"):
            cur.execute(
                f"""
                CREATE OR REPLACE TABLE {dw_tbl}
                CLUSTER BY (TO_DATE({pickup_col}), "VendorID")
                AS SELECT * FROM {staging_tbl}
                """
            )
        else:
            cur.execute(
                f"""
                CREATE OR REPLACE TABLE {dw_tbl}
                CLUSTER BY (TO_DATE("dropOff_datetime"), "dispatching_base_num")
                AS SELECT * FROM {staging_tbl}
                """
            )

        # 4. Homework verification metrics
        cur.execute(f"SELECT COUNT(*) FROM {dw_tbl}")
        total_rows = cur.fetchone()[0]

        cur.execute(f'SELECT COUNT(DISTINCT "PULocationID") FROM {dw_tbl}')
        distinct_pu = cur.fetchone()[0]

        cur.execute(f'SELECT COUNT(*) FROM {dw_tbl} WHERE "fare_amount" = 0')
        zero_fare_rows = cur.fetchone()[0]

    metrics = {
        "staging_table": staging_tbl,
        "core_table": core_tbl,
        "dw_table": dw_tbl,
        "total_rows": total_rows,
        "distinct_pu_locations": distinct_pu,
        "zero_fare_rows": zero_fare_rows,
    }
    logger.info("Snowflake verification metrics: %s", metrics)
    return metrics


def main() -> None:
    parser = argparse.ArgumentParser(description="Load RustFS Parquet into Snowflake (STAGING/CORE/DATA_WAREHOUSE)")
    parser.add_argument("--dataset", default="yellow", choices=["yellow", "green", "fhv"])
    parser.add_argument("--year", default="2024")
    args = parser.parse_args()

    conn = get_snowflake_connection()
    try:
        ensure_snowflake_resources(conn)
        stage_minio_parquet_to_snowflake(conn, dataset=args.dataset, year=args.year)
        build_warehouse_layers(conn, dataset=args.dataset, year=args.year)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
