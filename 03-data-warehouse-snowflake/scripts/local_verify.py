"""
Local DuckDB verification script for Module 03 Parquet files (raw/bronze/parquet).
Computes the exact same homework metrics as Snowflake/BigQuery without requiring cloud credentials.
"""

from __future__ import annotations

import argparse
import logging
from pathlib import Path
from typing import Dict

import duckdb

from scripts.config import MODULE_DIR

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def verify_local_parquet(parquet_glob: str) -> Dict[str, int]:
    """Run Module 03 homework analytical checks locally using DuckDB."""
    con = duckdb.connect(database=":memory:")
    total_rows = con.execute(f"SELECT COUNT(*) FROM read_parquet('{parquet_glob}')").fetchone()[0]
    distinct_pu = con.execute(
        f"SELECT COUNT(DISTINCT PULocationID) FROM read_parquet('{parquet_glob}')"
    ).fetchone()[0]
    zero_fare = con.execute(
        f"SELECT COUNT(*) FROM read_parquet('{parquet_glob}') WHERE fare_amount = 0"
    ).fetchone()[0]
    distinct_vendors = con.execute(
        f"SELECT COUNT(DISTINCT VendorID) FROM read_parquet('{parquet_glob}')"
    ).fetchone()[0]

    return {
        "total_rows": int(total_rows),
        "distinct_pu_location_id": int(distinct_pu),
        "zero_fare_rows": int(zero_fare),
        "distinct_vendor_id": int(distinct_vendors),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify Module 03 Parquet files locally via DuckDB")
    parser.add_argument(
        "--glob",
        default=str(MODULE_DIR / "data" / "raw" / "yellow_2024" / "*.parquet"),
        help="Glob path to local parquet files",
    )
    args = parser.parse_args()
    metrics = verify_local_parquet(args.glob.replace("\\", "/"))
    for k, v in metrics.items():
        logger.info("%s: %s", k, v)


if __name__ == "__main__":
    main()
