FROM apache/airflow:2.10.3-python3.11

USER root
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && apt-get clean && rm -rf /var/lib/apt/lists/*
USER airflow
RUN mkdir -p /opt/airflow/data

COPY requirements.txt /requirements.txt

RUN pip install --no-cache-dir \
    "apache-airflow==2.10.3" \
    -r /requirements.txt

# dbt and Airflow can require different versions of shared Python packages.
COPY requirements-dbt.txt /requirements-dbt.txt
RUN python -m venv /home/airflow/dbt-venv \
    && /home/airflow/dbt-venv/bin/python -m pip install --no-cache-dir -r /requirements-dbt.txt \
    && /home/airflow/dbt-venv/bin/python -m pip check \
    && mkdir -p /home/airflow/.local/bin \
    && ln -s /home/airflow/dbt-venv/bin/dbt /home/airflow/.local/bin/dbt
