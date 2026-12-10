-- ==============================================================================
-- 03_snowflake_hw.sql
-- 1-to-1 Snowflake equivalent of Module 03 Homework queries
-- (Yellow Taxi 2024-01..06 & FHV 2019 equivalence).
-- ==============================================================================

USE WAREHOUSE COMPUTE_WH;
USE DATABASE NYC_TAXI_DB;

-- Q1: Count of records for the 2024 Yellow Taxi Data (Jan-Jun 2024)
SELECT COUNT(*) AS total_records
FROM NYC_TAXI_DB.DATA_WAREHOUSE.yellow_tripdata_2024_clustered;

-- Q2: Estimated data read: Stage (external-like) vs Materialized table
--     Run both and inspect BYTES_SCANNED in Query Profile / QUERY_HISTORY
SELECT COUNT(DISTINCT("PULocationID")) AS distinct_pu_stage
FROM (
    SELECT $1:PULocationID::INT AS "PULocationID"
    FROM @NYC_TAXI_DB.STAGING.TAXI_STAGE/yellow_2024/
);

SELECT COUNT(DISTINCT("PULocationID")) AS distinct_pu_materialized
FROM NYC_TAXI_DB.CORE.yellow_tripdata_2024_non_clustered;

-- Q3: Columnar storage effect — select 1 column vs 2 columns
SELECT "PULocationID"
FROM NYC_TAXI_DB.CORE.yellow_tripdata_2024_non_clustered;

SELECT "PULocationID", "DOLocationID"
FROM NYC_TAXI_DB.CORE.yellow_tripdata_2024_non_clustered;

-- Q4: How many records have a fare_amount of 0?
SELECT COUNT(*) AS zero_fare_records
FROM NYC_TAXI_DB.DATA_WAREHOUSE.yellow_tripdata_2024_clustered
WHERE "fare_amount" = 0;

-- Q5/Q6: Partition/Cluster pruning comparison
--        Filter by tpep_dropoff_datetime between 2024-03-01 and 2024-03-15
SELECT DISTINCT("VendorID")
FROM NYC_TAXI_DB.CORE.yellow_tripdata_2024_non_clustered
WHERE TO_DATE("tpep_dropoff_datetime") BETWEEN '2024-03-01' AND '2024-03-15';

SELECT DISTINCT("VendorID")
FROM NYC_TAXI_DB.DATA_WAREHOUSE.yellow_tripdata_2024_clustered
WHERE TO_DATE("tpep_dropoff_datetime") BETWEEN '2024-03-01' AND '2024-03-15';
