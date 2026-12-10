FROM python:3.11-slim-bookworm

RUN apt-get update \
    && apt-get install -y --no-install-recommends openjdk-17-jre-headless \
    && rm -rf /var/lib/apt/lists/*

RUN python -m pip install --no-cache-dir \
    'pyspark==3.5.3' \
    'dbt-core>=1.10.6,<1.12' \
    'dbt-snowflake>=1.10,<1.12' \
    && python -m pip check
