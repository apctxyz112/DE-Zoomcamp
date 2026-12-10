-- ==============================================================================
-- 01_snowflake_setup.sql
-- Sets up Snowflake Database, Schemas (STAGING, CORE, DATA_WAREHOUSE),
-- File Format, and Named Internal Stage for Module 03.
-- ==============================================================================

CREATE WAREHOUSE IF NOT EXISTS COMPUTE_WH
    WAREHOUSE_SIZE = 'XSMALL'
    AUTO_SUSPEND = 60
    AUTO_RESUME = TRUE;

CREATE DATABASE IF NOT EXISTS NYC_TAXI_DB;
USE DATABASE NYC_TAXI_DB;

-- Layer 1: STAGING (Raw ingested Parquet/CSV via COPY INTO)
CREATE SCHEMA IF NOT EXISTS STAGING;

-- Layer 2: CORE (Non-clustered baseline tables / normalized entities)
CREATE SCHEMA IF NOT EXISTS CORE;

-- Layer 3: DATA_WAREHOUSE (Clustered analytical tables for BI & ML)
CREATE SCHEMA IF NOT EXISTS DATA_WAREHOUSE;

USE SCHEMA STAGING;

CREATE FILE FORMAT IF NOT EXISTS PARQUET_FORMAT
    TYPE = 'PARQUET'
    COMPRESSION = 'SNAPPY';

CREATE STAGE IF NOT EXISTS TAXI_STAGE
    FILE_FORMAT = PARQUET_FORMAT;
