"""Environment-based configuration for S3 object storage, Snowflake, and ML serving."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import List

from dotenv import load_dotenv

MODULE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(MODULE_DIR / ".env")


@dataclass(frozen=True)
class MinIOConfig:
    endpoint: str
    access_key: str
    secret_key: str
    secure: bool
    bucket: str


@dataclass(frozen=True)
class SnowflakeConfig:
    account: str
    user: str
    password: str
    role: str
    warehouse: str
    database: str
    schema_staging: str
    schema_core: str
    schema_dw: str
    stage: str
    private_key_path: str = ""
    private_key_passphrase: str = ""

    def validate(self) -> None:
        """Raise ValueError if required Snowflake credentials are missing or placeholders."""
        placeholders = {"", "your_account_identifier", "your_snowflake_user", "your_snowflake_password"}
        missing = []
        if self.account in placeholders:
            missing.append("SNOWFLAKE_ACCOUNT")
        if self.user in placeholders:
            missing.append("SNOWFLAKE_USER")
        if self.password in placeholders and not self.private_key_path:
            missing.append("SNOWFLAKE_PRIVATE_KEY_PATH or SNOWFLAKE_PASSWORD")
        if missing:
            raise ValueError(
                f"Missing or placeholder Snowflake environment variables: {', '.join(missing)}. "
                "Please copy .env.example to .env and set your Snowflake credentials."
            )


def get_minio_config() -> MinIOConfig:
    return MinIOConfig(
        endpoint=os.getenv("S3_ENDPOINT", os.getenv("MINIO_ENDPOINT", "localhost:19000")),
        access_key=os.getenv("S3_ACCESS_KEY", os.getenv("MINIO_ROOT_USER", "minioadmin")),
        secret_key=os.getenv("S3_SECRET_KEY", os.getenv("MINIO_ROOT_PASSWORD", "minioadmin")),
        secure=os.getenv("S3_SECURE", os.getenv("MINIO_SECURE", "false")).lower() == "true",
        bucket=os.getenv("S3_BUCKET", os.getenv("MINIO_BUCKET", "nyc-taxi-lake")),
    )


def get_snowflake_config() -> SnowflakeConfig:
    return SnowflakeConfig(
        account=os.getenv("SNOWFLAKE_ACCOUNT", ""),
        user=os.getenv("SNOWFLAKE_USER", ""),
        password=os.getenv("SNOWFLAKE_PASSWORD", ""),
        role=os.getenv("SNOWFLAKE_ROLE", "ACCOUNTADMIN"),
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE", "COMPUTE_WH"),
        database=os.getenv("SNOWFLAKE_DATABASE", "NYC_TAXI_DB"),
        schema_staging=os.getenv("SNOWFLAKE_SCHEMA_STAGING", "STAGING"),
        schema_core=os.getenv("SNOWFLAKE_SCHEMA_CORE", "CORE"),
        schema_dw=os.getenv("SNOWFLAKE_SCHEMA_DW", "DATA_WAREHOUSE"),
        stage=os.getenv("SNOWFLAKE_STAGE", "TAXI_STAGE"),
        private_key_path=os.getenv("SNOWFLAKE_PRIVATE_KEY_PATH", ""),
        private_key_passphrase=os.getenv("SNOWFLAKE_PRIVATE_KEY_PASSPHRASE", ""),
    )


def get_taxi_months() -> List[str]:
    raw = os.getenv("TAXI_MONTHS", "01,02,03,04,05,06")
    return [m.strip().zfill(2) for m in raw.split(",") if m.strip()]


def get_taxi_year() -> str:
    return os.getenv("TAXI_YEAR", "2024")
