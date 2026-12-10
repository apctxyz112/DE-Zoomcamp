"""
Ingest NYC Taxi Parquet data using Python + dlt metadata tracking into RustFS
organized by Raw / Bronze / Parquet layers.

Replaces: 03-data-warehouse/load_yellow_taxi_data.py & DLT_upload_to_GCP.ipynb
"""

from __future__ import annotations

import argparse
import logging
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

import dlt
import pyarrow as pa
import pyarrow.parquet as pq
import requests
from minio import Minio

from scripts.config import MODULE_DIR, get_minio_config, get_taxi_months, get_taxi_year

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

CDN_BASE_URL = "https://d37ci6vzurychx.cloudfront.net/trip-data"


def get_minio_client() -> Minio:
    cfg = get_minio_config()
    return Minio(
        cfg.endpoint,
        access_key=cfg.access_key,
        secret_key=cfg.secret_key,
        secure=cfg.secure,
    )


def ensure_minio_bucket(client: Optional[Minio] = None, bucket_name: Optional[str] = None) -> str:
    cfg = get_minio_config()
    client = client or get_minio_client()
    bucket = bucket_name or cfg.bucket
    if not client.bucket_exists(bucket):
        client.make_bucket(bucket)
        logger.info("Created RustFS bucket: %s", bucket)
    else:
        logger.info("RustFS bucket exists: %s", bucket)
    return bucket


def download_parquet_file(dataset: str, year: str, month: str, download_dir: Path) -> Path:
    """Download a monthly NYC Taxi Parquet file from CloudFront CDN."""
    filename = f"{dataset}_tripdata_{year}-{month}.parquet"
    url = f"{CDN_BASE_URL}/{filename}"
    download_dir.mkdir(parents=True, exist_ok=True)
    target_path = download_dir / filename

    if target_path.exists() and target_path.stat().st_size > 0:
        logger.info("Using cached local file: %s", target_path)
        return target_path

    logger.info("Downloading %s -> %s", url, target_path)
    with requests.get(url, stream=True, timeout=120) as resp:
        resp.raise_for_status()
        with open(target_path, "wb") as f:
            for chunk in resp.iter_content(chunk_size=8 * 1024 * 1024):
                if chunk:
                    f.write(chunk)
    logger.info("Downloaded %s (%.2f MB)", filename, target_path.stat().st_size / (1024 * 1024))
    return target_path


def transform_to_bronze_parquet(raw_path: Path, bronze_path: Path) -> Dict[str, object]:
    """
    Validate Parquet schema, add ingestion lineage columns (_source_file, _ingested_at_utc),
    and write to Bronze Parquet. Returns file metadata for dlt tracking.
    """
    bronze_path.parent.mkdir(parents=True, exist_ok=True)
    table = pq.read_table(raw_path)
    num_rows = table.num_rows
    ingested_at = datetime.now(timezone.utc).isoformat()

    if "_source_file" not in table.column_names:
        table = table.append_column(
            "_source_file", pa.array([raw_path.name] * num_rows, type=pa.string())
        )
    if "_ingested_at_utc" not in table.column_names:
        table = table.append_column(
            "_ingested_at_utc", pa.array([ingested_at] * num_rows, type=pa.string())
        )

    pq.write_table(table, bronze_path, compression="snappy")
    return {
        "file_name": raw_path.name,
        "row_count": num_rows,
        "columns": table.num_columns,
        "raw_bytes": raw_path.stat().st_size,
        "bronze_bytes": bronze_path.stat().st_size,
        "ingested_at_utc": ingested_at,
    }


def record_ingestion_with_dlt(records: List[Dict[str, object]], data_dir: Path) -> None:
    """
    Use dlt to normalize and persist ingestion lineage/audit metadata locally (DuckDB)
    so every batch run has an auditable dlt load_id.
    """
    dlt_dir = data_dir / "dlt_pipelines"
    dlt_dir.mkdir(parents=True, exist_ok=True)

    @dlt.resource(name="taxi_ingestion_manifest", write_disposition="append")
    def manifest_resource():
        yield from records

    pipeline = dlt.pipeline(
        pipeline_name="nyc_taxi_minio_ingestion",
        destination=dlt.destinations.duckdb(str(dlt_dir / "ingestion_manifest.duckdb")),
        dataset_name="ingestion_audit",
        pipelines_dir=str(dlt_dir),
    )
    load_info = pipeline.run(manifest_resource())
    logger.info("dlt audit pipeline completed: %s", load_info)


def upload_layers_to_minio(
    raw_path: Path,
    bronze_path: Path,
    dataset: str,
    year: str,
    client: Optional[Minio] = None,
    bucket: Optional[str] = None,
) -> Dict[str, str]:
    """Upload raw, bronze, and analytical parquet objects to RustFS."""
    client = client or get_minio_client()
    bucket = ensure_minio_bucket(client, bucket)
    ingest_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    raw_key = f"raw/{dataset}_{year}/{raw_path.name}"
    bronze_key = f"bronze/{dataset}_{year}/ingest_date={ingest_date}/{bronze_path.name}"
    parquet_key = f"parquet/{dataset}_{year}/{raw_path.name}"

    client.fput_object(bucket, raw_key, str(raw_path), content_type="application/octet-stream")
    client.fput_object(bucket, bronze_key, str(bronze_path), content_type="application/octet-stream")
    client.fput_object(bucket, parquet_key, str(raw_path), content_type="application/octet-stream")

    logger.info("Uploaded to RustFS bucket '%s': %s, %s, %s", bucket, raw_key, bronze_key, parquet_key)
    return {"raw_key": raw_key, "bronze_key": bronze_key, "parquet_key": parquet_key}


def run_ingestion(
    dataset: str = "yellow",
    year: str = "2024",
    months: Optional[List[str]] = None,
    skip_minio: bool = False,
) -> List[Dict[str, object]]:
    months = months or get_taxi_months()
    data_dir = Path(os.getenv("TAXI_DATA_DIR", str(MODULE_DIR / "data")))
    raw_dir = data_dir / "raw" / f"{dataset}_{year}"
    bronze_dir = data_dir / "bronze" / f"{dataset}_{year}"

    manifest_records: List[Dict[str, object]] = []
    minio_client = None if skip_minio else get_minio_client()

    for month in months:
        raw_path = download_parquet_file(dataset, year, month, raw_dir)
        bronze_path = bronze_dir / raw_path.name
        meta = transform_to_bronze_parquet(raw_path, bronze_path)
        meta["dataset"] = dataset
        meta["year"] = year
        meta["month"] = month

        if not skip_minio and minio_client is not None:
            keys = upload_layers_to_minio(raw_path, bronze_path, dataset, year, client=minio_client)
            meta.update(keys)

        manifest_records.append(meta)

    record_ingestion_with_dlt(manifest_records, data_dir)
    return manifest_records


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest NYC Taxi Parquet into RustFS (Raw/Bronze/Parquet)")
    parser.add_argument("--dataset", default="yellow", choices=["yellow", "green", "fhv"], help="Taxi dataset")
    parser.add_argument("--year", default=get_taxi_year(), help="Year (e.g. 2024)")
    parser.add_argument("--months", default=",".join(get_taxi_months()), help="Comma-separated months, e.g. 01,02")
    parser.add_argument("--skip-minio", action="store_true", help="Only download + bronze + dlt locally")
    args = parser.parse_args()

    months = [m.strip().zfill(2) for m in args.months.split(",") if m.strip()]
    results = run_ingestion(dataset=args.dataset, year=args.year, months=months, skip_minio=args.skip_minio)
    total_rows = sum(r["row_count"] for r in results)
    logger.info("Ingestion finished: %d files, %d total rows.", len(results), total_rows)


if __name__ == "__main__":
    main()
