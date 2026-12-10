-- ==============================================================================
-- 02_snowflake_warehouse_demo.sql
-- 1-to-1 Snowflake equivalent of 03-data-warehouse/big_query.sql
-- Demonstrates Stage queries, Non-Clustered vs Clustered tables, and Pruning.
-- ==============================================================================

USE WAREHOUSE COMPUTE_WH;
USE DATABASE NYC_TAXI_DB;

-- 1. Query Parquet directly in Named Internal Stage (analogous to BigQuery External Table)
SELECT
    $1:VendorID::INT AS VendorID,
    $1:tpep_pickup_datetime::TIMESTAMP_NTZ AS tpep_pickup_datetime,
    $1:PULocationID::INT AS PULocationID,
    $1:fare_amount::FLOAT AS fare_amount
FROM @NYC_TAXI_DB.STAGING.TAXI_STAGE/yellow_2024/
LIMIT 10;

-- 2. Create a Non-Clustered table in CORE (analogous to yellow_tripdata_non_partitioned)
CREATE OR REPLACE TABLE NYC_TAXI_DB.CORE.yellow_tripdata_2024_non_clustered AS
SELECT *
FROM NYC_TAXI_DB.STAGING.yellow_tripdata_2024;

-- 3. Create a Clustered table in DATA_WAREHOUSE
--    (Snowflake uses Micro-partitions + CLUSTER BY instead of BigQuery PARTITION BY + CLUSTER BY)
CREATE OR REPLACE TABLE NYC_TAXI_DB.DATA_WAREHOUSE.yellow_tripdata_2024_clustered
CLUSTER BY (TO_DATE("tpep_pickup_datetime"), "VendorID")
AS
SELECT *
FROM NYC_TAXI_DB.STAGING.yellow_tripdata_2024;

-- 4. Impact of Clustering / Micro-partition Pruning (compare PARTITIONS_SCANNED in Query Profile)
-- Non-clustered scan
SELECT DISTINCT("VendorID")
FROM NYC_TAXI_DB.CORE.yellow_tripdata_2024_non_clustered
WHERE TO_DATE("tpep_pickup_datetime") BETWEEN '2024-06-01' AND '2024-06-30';

-- Clustered scan
SELECT DISTINCT("VendorID")
FROM NYC_TAXI_DB.DATA_WAREHOUSE.yellow_tripdata_2024_clustered
WHERE TO_DATE("tpep_pickup_datetime") BETWEEN '2024-06-01' AND '2024-06-30';

-- 5. Inspect Snowflake Clustering & Micro-partition metadata
--    (analogous to BigQuery INFORMATION_SCHEMA.PARTITIONS)
SELECT SYSTEM$CLUSTERING_INFORMATION(
    'NYC_TAXI_DB.DATA_WAREHOUSE.yellow_tripdata_2024_clustered',
    '(TO_DATE("tpep_pickup_datetime"), "VendorID")'
);

-- 6. Compare Bytes Scanned & Partitions Scanned in recent Query History
SELECT
    QUERY_ID,
    LEFT(QUERY_TEXT, 90) AS QUERY_SNIPPET,
    PARTITIONS_SCANNED,
    PARTITIONS_TOTAL,
    BYTES_SCANNED / (1024 * 1024) AS MB_SCANNED,
    TOTAL_ELAPSED_TIME AS ELAPSED_MS
FROM TABLE(NYC_TAXI_DB.INFORMATION_SCHEMA.QUERY_HISTORY(RESULT_LIMIT => 15))
WHERE QUERY_TEXT ILIKE '%yellow_tripdata_2024%'
ORDER BY START_TIME DESC;
