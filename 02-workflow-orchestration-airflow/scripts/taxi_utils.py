"""Shared utilities for NYC Taxi ETL/ELT pipelines (PostgreSQL, MinIO, Snowflake)."""

from __future__ import annotations

import gzip
import logging
import os
import shutil
import tempfile
from pathlib import Path
from typing import Dict, List

import psycopg2
from cryptography.hazmat.primitives import serialization
import requests
from minio import Minio
import snowflake.connector

logger = logging.getLogger(__name__)

# Schema definitions shared across PostgreSQL and Snowflake loaders
TAXI_SCHEMAS: Dict[str, Dict[str, object]] = {
    "yellow": {
        "pickup_col": "tpep_pickup_datetime",
        "dropoff_col": "tpep_dropoff_datetime",
        "csv_columns": [
            "VendorID",
            "tpep_pickup_datetime",
            "tpep_dropoff_datetime",
            "passenger_count",
            "trip_distance",
            "RatecodeID",
            "store_and_fwd_flag",
            "PULocationID",
            "DOLocationID",
            "payment_type",
            "fare_amount",
            "extra",
            "mta_tax",
            "tip_amount",
            "tolls_amount",
            "improvement_surcharge",
            "total_amount",
            "congestion_surcharge",
        ],
        "pg_columns_ddl": """
            unique_row_id          text,
            filename               text,
            VendorID               text,
            tpep_pickup_datetime   timestamp,
            tpep_dropoff_datetime  timestamp,
            passenger_count        integer,
            trip_distance          double precision,
            RatecodeID             text,
            store_and_fwd_flag     text,
            PULocationID           text,
            DOLocationID           text,
            payment_type           integer,
            fare_amount            double precision,
            extra                  double precision,
            mta_tax                double precision,
            tip_amount             double precision,
            tolls_amount           double precision,
            improvement_surcharge  double precision,
            total_amount           double precision,
            congestion_surcharge   double precision
        """,
        "sf_columns_ddl": """
            unique_row_id          VARCHAR(64),
            filename               VARCHAR(255),
            VendorID               VARCHAR(64),
            tpep_pickup_datetime   TIMESTAMP_NTZ,
            tpep_dropoff_datetime  TIMESTAMP_NTZ,
            passenger_count        INTEGER,
            trip_distance          FLOAT,
            RatecodeID             VARCHAR(64),
            store_and_fwd_flag     VARCHAR(16),
            PULocationID           VARCHAR(64),
            DOLocationID           VARCHAR(64),
            payment_type           INTEGER,
            fare_amount            FLOAT,
            extra                  FLOAT,
            mta_tax                FLOAT,
            tip_amount             FLOAT,
            tolls_amount           FLOAT,
            improvement_surcharge  FLOAT,
            total_amount           FLOAT,
            congestion_surcharge   FLOAT
        """,
    },
    "green": {
        "pickup_col": "lpep_pickup_datetime",
        "dropoff_col": "lpep_dropoff_datetime",
        "csv_columns": [
            "VendorID",
            "lpep_pickup_datetime",
            "lpep_dropoff_datetime",
            "store_and_fwd_flag",
            "RatecodeID",
            "PULocationID",
            "DOLocationID",
            "passenger_count",
            "trip_distance",
            "fare_amount",
            "extra",
            "mta_tax",
            "tip_amount",
            "tolls_amount",
            "ehail_fee",
            "improvement_surcharge",
            "total_amount",
            "payment_type",
            "trip_type",
            "congestion_surcharge",
        ],
        "pg_columns_ddl": """
            unique_row_id          text,
            filename               text,
            VendorID               text,
            lpep_pickup_datetime   timestamp,
            lpep_dropoff_datetime  timestamp,
            store_and_fwd_flag     text,
            RatecodeID             text,
            PULocationID           text,
            DOLocationID           text,
            passenger_count        integer,
            trip_distance          double precision,
            fare_amount            double precision,
            extra                  double precision,
            mta_tax                double precision,
            tip_amount             double precision,
            tolls_amount           double precision,
            ehail_fee              double precision,
            improvement_surcharge  double precision,
            total_amount           double precision,
            payment_type           integer,
            trip_type              integer,
            congestion_surcharge   double precision
        """,
        "sf_columns_ddl": """
            unique_row_id          VARCHAR(64),
            filename               VARCHAR(255),
            VendorID               VARCHAR(64),
            lpep_pickup_datetime   TIMESTAMP_NTZ,
            lpep_dropoff_datetime  TIMESTAMP_NTZ,
            store_and_fwd_flag     VARCHAR(16),
            RatecodeID             VARCHAR(64),
            PULocationID           VARCHAR(64),
            DOLocationID           VARCHAR(64),
            passenger_count        INTEGER,
            trip_distance          FLOAT,
            fare_amount            FLOAT,
            extra                  FLOAT,
            mta_tax                FLOAT,
            tip_amount             FLOAT,
            tolls_amount           FLOAT,
            ehail_fee              FLOAT,
            improvement_surcharge  FLOAT,
            total_amount           FLOAT,
            payment_type           INTEGER,
            trip_type              INTEGER,
            congestion_surcharge   FLOAT
        """,
    },
}


def validate_taxi_type(taxi: str) -> Dict[str, object]:
    """Validate taxi type and return its schema metadata."""
    if taxi not in TAXI_SCHEMAS:
        raise ValueError(f"Unsupported taxi type '{taxi}'. Expected 'yellow' or 'green'.")
    return TAXI_SCHEMAS[taxi]


def build_taxi_filename(taxi: str, year: str, month: str) -> str:
    """Return canonical NYC TLC CSV filename."""
    return f"{taxi}_tripdata_{year}-{month}.csv"


def download_and_extract_taxi_csv(
    taxi: str, year: str, month: str, output_dir: str = "/opt/airflow/data/tmp"
) -> str:
    """Download .csv.gz from DataTalksClub NYC TLC releases and decompress to CSV."""
    validate_taxi_type(taxi)
    csv_filename = build_taxi_filename(taxi, year, month)
    url = (
        f"https://github.com/DataTalksClub/nyc-tlc-data/releases/download/"
        f"{taxi}/{csv_filename}.gz"
    )

    os.makedirs(output_dir, exist_ok=True)
    run_dir = Path(tempfile.mkdtemp(prefix="taxi-", dir=output_dir))
    gz_path = run_dir / f"{csv_filename}.gz"
    csv_path = run_dir / csv_filename

    try:
        logger.info("Downloading %s -> %s", url, gz_path)
        with requests.get(url, stream=True, timeout=300) as resp:
            resp.raise_for_status()
            with open(gz_path, "wb") as f:
                for chunk in resp.iter_content(chunk_size=1024 * 1024):
                    if chunk:
                        f.write(chunk)

        logger.info("Decompressing %s -> %s", gz_path, csv_path)
        with gzip.open(gz_path, "rb") as f_in, open(csv_path, "wb") as f_out:
            shutil.copyfileobj(f_in, f_out)

        gz_path.unlink(missing_ok=True)
    except Exception:
        shutil.rmtree(run_dir, ignore_errors=True)
        raise
    return str(csv_path)


def get_postgres_connection():
    """Create a psycopg2 connection to the local ny_taxi PostgreSQL database."""
    return psycopg2.connect(
        host=os.getenv("NY_TAXI_PG_HOST", "ny-taxi-postgres"),
        port=int(os.getenv("NY_TAXI_PG_PORT_INTERNAL", "5432")),
        dbname=os.getenv("NY_TAXI_PG_DB", "ny_taxi"),
        user=os.getenv("NY_TAXI_PG_USER", "root"),
        password=os.getenv("NY_TAXI_PG_PASSWORD", "root"),
    )


def load_csv_to_postgres(csv_path: str, taxi: str) -> int:
    """Load a local NYC Taxi CSV into PostgreSQL staging table and MERGE into final table."""
    schema = validate_taxi_type(taxi)
    csv_columns: List[str] = schema["csv_columns"]  # type: ignore[assignment]
    pickup_col = str(schema["pickup_col"])
    dropoff_col = str(schema["dropoff_col"])
    pg_ddl = str(schema["pg_columns_ddl"])

    table = f"public.{taxi}_tripdata"
    staging_table = f"public.{taxi}_tripdata_staging"
    filename = Path(csv_path).name

    all_cols = ["unique_row_id", "filename"] + csv_columns
    cols_joined = ", ".join(all_cols)
    values_joined = ", ".join(f"S.{col}" for col in all_cols)
    csv_cols_joined = ", ".join(csv_columns)

    with get_postgres_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(f"CREATE TABLE IF NOT EXISTS {table} ({pg_ddl});")
            cur.execute(f"CREATE TABLE IF NOT EXISTS {staging_table} ({pg_ddl});")
            cur.execute(f"TRUNCATE TABLE {staging_table};")

            copy_sql = (
                f"COPY {staging_table} ({csv_cols_joined}) "
                f"FROM STDIN WITH (FORMAT csv, HEADER true)"
            )
            logger.info("Running COPY into %s from %s", staging_table, csv_path)
            with open(csv_path, "r", encoding="utf-8") as f:
                cur.copy_expert(copy_sql, f)

            cur.execute(
                f"""
                UPDATE {staging_table}
                SET
                    unique_row_id = md5(
                        COALESCE(CAST(VendorID AS text), '') ||
                        COALESCE(CAST({pickup_col} AS text), '') ||
                        COALESCE(CAST({dropoff_col} AS text), '') ||
                        COALESCE(PULocationID, '') ||
                        COALESCE(DOLocationID, '') ||
                        COALESCE(CAST(fare_amount AS text), '') ||
                        COALESCE(CAST(trip_distance AS text), '')
                    ),
                    filename = %s;
                """,
                (filename,),
            )

            cur.execute(
                f"""
                MERGE INTO {table} AS T
                USING (
                    SELECT DISTINCT ON (unique_row_id) *
                    FROM {staging_table}
                    ORDER BY unique_row_id, ctid
                ) AS S
                ON T.unique_row_id = S.unique_row_id
                WHEN NOT MATCHED THEN
                    INSERT ({cols_joined})
                    VALUES ({values_joined});
                """
            )
            affected = cur.rowcount
        conn.commit()

    logger.info("Merged %s rows into %s", affected, table)
    return affected


def get_minio_client() -> Minio:
    """Create an S3-compatible MinIO client from environment variables."""
    endpoint = os.getenv("MINIO_ENDPOINT", "minio:9000")
    access_key = os.getenv("MINIO_ROOT_USER", "minioadmin")
    secret_key = os.getenv("MINIO_ROOT_PASSWORD", "minioadmin")
    secure = os.getenv("MINIO_SECURE", "false").lower() == "true"
    return Minio(endpoint, access_key=access_key, secret_key=secret_key, secure=secure)


def ensure_minio_bucket(bucket_name: str | None = None) -> str:
    """Create the MinIO bucket if it does not already exist."""
    bucket = bucket_name or os.getenv("MINIO_BUCKET", "nyc-taxi-raw")
    client = get_minio_client()
    if not client.bucket_exists(bucket):
        client.make_bucket(bucket)
        logger.info("Created MinIO bucket: %s", bucket)
    else:
        logger.info("MinIO bucket already exists: %s", bucket)
    return bucket


def upload_file_to_minio(local_path: str, object_name: str, bucket_name: str | None = None) -> str:
    """Upload a local file to MinIO and return its s3:// URI."""
    bucket = ensure_minio_bucket(bucket_name)
    client = get_minio_client()
    client.fput_object(bucket, object_name, local_path, content_type="text/csv")
    uri = f"s3://{bucket}/{object_name}"
    logger.info("Uploaded %s -> %s", local_path, uri)
    return uri


def get_snowflake_connection(*, use_namespace: bool = True):
    """Connect with the configured namespace once it has been created."""
    account = os.getenv("SNOWFLAKE_ACCOUNT")
    user = os.getenv("SNOWFLAKE_USER")
    key_path = os.getenv("SNOWFLAKE_PRIVATE_KEY_PATH")
    password = os.getenv("SNOWFLAKE_PASSWORD")
    if not account or not user or account == "your_account_identifier" or not (key_path or password):
        raise ValueError(
            "Set SNOWFLAKE_ACCOUNT, SNOWFLAKE_USER, and a private key or password in .env."
        )

    if key_path:
        passphrase = os.getenv("SNOWFLAKE_PRIVATE_KEY_PASSPHRASE")
        key = serialization.load_pem_private_key(
            Path(key_path).read_bytes(),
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
    else:
        credentials = {"password": password}

    namespace = {}
    if use_namespace:
        namespace["database"] = os.getenv("SNOWFLAKE_DATABASE", "NYC_TAXI_DB")
        namespace["schema"] = os.getenv("SNOWFLAKE_SCHEMA", "RAW")

    return snowflake.connector.connect(
        account=account,
        user=user,
        role=os.getenv("SNOWFLAKE_ROLE", "ACCOUNTADMIN"),
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE", "COMPUTE_WH"),
        **namespace,
        **credentials,
    )


def ensure_snowflake_resources() -> None:
    """Create Snowflake database, schemas (RAW & ANALYTICS), and named Internal Stage."""
    database = os.getenv("SNOWFLAKE_DATABASE", "NYC_TAXI_DB")
    raw_schema = os.getenv("SNOWFLAKE_SCHEMA", "RAW")
    dbt_schema = os.getenv("SNOWFLAKE_DBT_SCHEMA", "ANALYTICS")
    stage_name = os.getenv("SNOWFLAKE_STAGE", "NYC_TAXI_INTERNAL_STAGE")

    with get_snowflake_connection(use_namespace=False) as conn:
        with conn.cursor() as cur:
            cur.execute(f"CREATE DATABASE IF NOT EXISTS {database};")
            cur.execute(f"USE DATABASE {database};")
            cur.execute(f"CREATE SCHEMA IF NOT EXISTS {raw_schema};")
            cur.execute(f"CREATE SCHEMA IF NOT EXISTS {dbt_schema};")
            cur.execute(f"USE SCHEMA {raw_schema};")
            for taxi, schema in TAXI_SCHEMAS.items():
                cur.execute(f"CREATE TABLE IF NOT EXISTS {taxi}_tripdata ({schema['sf_columns_ddl']});")
            cur.execute(
                f"""
                CREATE STAGE IF NOT EXISTS {stage_name}
                FILE_FORMAT = (
                    TYPE = 'CSV'
                    FIELD_OPTIONALLY_ENCLOSED_BY = '"'
                    SKIP_HEADER = 1
                    NULL_IF = ('', 'NULL', 'null')
                    EMPTY_FIELD_AS_NULL = TRUE
                );
                """
            )
    logger.info(
        "Snowflake resources ready: %s.%s (stage: %s) and %s.%s",
        database,
        raw_schema,
        stage_name,
        database,
        dbt_schema,
    )


def load_minio_object_to_snowflake(
    object_name: str,
    taxi: str,
    year: str,
    month: str,
    bucket_name: str | None = None,
) -> None:
    """
    Download CSV from MinIO, upload to Snowflake Internal Stage via PUT,
    COPY INTO monthly staging table, compute unique_row_id, and MERGE into main table.
    """
    schema = validate_taxi_type(taxi)
    csv_columns: List[str] = schema["csv_columns"]  # type: ignore[assignment]
    pickup_col = str(schema["pickup_col"])
    dropoff_col = str(schema["dropoff_col"])
    sf_ddl = str(schema["sf_columns_ddl"])

    bucket = bucket_name or os.getenv("MINIO_BUCKET", "nyc-taxi-raw")
    database = os.getenv("SNOWFLAKE_DATABASE", "NYC_TAXI_DB")
    raw_schema = os.getenv("SNOWFLAKE_SCHEMA", "RAW")
    stage_name = os.getenv("SNOWFLAKE_STAGE", "NYC_TAXI_INTERNAL_STAGE")

    main_table = f"{database}.{raw_schema}.{taxi}_tripdata"
    monthly_table = f"{database}.{raw_schema}.{taxi}_tripdata_{year}_{month}"
    stage_ref = f"@{database}.{raw_schema}.{stage_name}/{taxi}/{year}/{month}"
    filename = Path(object_name).name

    all_cols = ["unique_row_id", "filename"] + csv_columns
    cols_joined = ", ".join(all_cols)
    values_joined = ", ".join(f"S.{col}" for col in all_cols)
    csv_cols_joined = ", ".join(csv_columns)

    with tempfile.TemporaryDirectory() as tmpdir:
        local_csv = Path(tmpdir) / filename
        client = get_minio_client()
        logger.info("Downloading s3://%s/%s -> %s", bucket, object_name, local_csv)
        client.fget_object(bucket, object_name, str(local_csv))

        with get_snowflake_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(f"USE DATABASE {database};")
                cur.execute(f"USE SCHEMA {raw_schema};")

                # 1. PUT local CSV into Snowflake Internal Stage (auto-compressed)
                put_sql = f"PUT 'file://{local_csv.as_posix()}' {stage_ref} AUTO_COMPRESS=TRUE OVERWRITE=TRUE;"
                logger.info("Uploading to Snowflake Internal Stage: %s", stage_ref)
                cur.execute(put_sql)

                # 2. Ensure main table & monthly staging table exist
                cur.execute(f"CREATE TABLE IF NOT EXISTS {main_table} ({sf_ddl});")
                cur.execute(f"CREATE OR REPLACE TABLE {monthly_table} ({sf_ddl});")

                # 3. COPY INTO monthly staging table from Internal Stage
                file_columns = ", ".join(f"${position}" for position in range(1, len(csv_columns) + 1))
                copy_sql = f"""
                    COPY INTO {monthly_table} ({csv_cols_joined})
                    FROM (SELECT {file_columns} FROM {stage_ref})
                    FILES = ('{filename}.gz')
                    ON_ERROR = 'ABORT_STATEMENT';
                """
                logger.info("Running COPY INTO %s", monthly_table)
                cur.execute(copy_sql)

                # 4. Populate unique_row_id and filename
                cur.execute(
                    f"""
                    UPDATE {monthly_table}
                    SET
                        unique_row_id = MD5(
                            COALESCE(CAST(VendorID AS VARCHAR), '') ||
                            COALESCE(CAST({pickup_col} AS VARCHAR), '') ||
                            COALESCE(CAST({dropoff_col} AS VARCHAR), '') ||
                            COALESCE(CAST(PULocationID AS VARCHAR), '') ||
                            COALESCE(CAST(DOLocationID AS VARCHAR), '') ||
                            COALESCE(CAST(fare_amount AS VARCHAR), '') ||
                            COALESCE(CAST(trip_distance AS VARCHAR), '')
                        ),
                        filename = %s;
                    """,
                    (filename,),
                )

                # 5. MERGE into main table (idempotent)
                cur.execute(
                    f"""
                    MERGE INTO {main_table} AS T
                    USING (
                        SELECT *
                        FROM {monthly_table}
                        QUALIFY ROW_NUMBER() OVER (
                            PARTITION BY unique_row_id ORDER BY {cols_joined}
                        ) = 1
                    ) AS S
                    ON T.unique_row_id = S.unique_row_id
                    WHEN NOT MATCHED THEN
                        INSERT ({cols_joined})
                        VALUES ({values_joined});
                    """
                )
    logger.info("Successfully merged %s into %s", filename, main_table)
