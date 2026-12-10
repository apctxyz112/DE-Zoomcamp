{{ config(materialized='table') }}

with yellow_trips as (
    select * from {{ ref('stg_yellow_tripdata') }}
),

green_trips as (
    select * from {{ ref('stg_green_tripdata') }}
),

trips_unioned as (
    select * from yellow_trips
    union all
    select * from green_trips
)

select
    unique_row_id,
    filename,
    service_type,
    vendor_id,
    pickup_datetime,
    dropoff_datetime,
    datediff('minute', pickup_datetime, dropoff_datetime) as trip_duration_minutes,
    passenger_count,
    trip_distance,
    ratecode_id,
    store_and_fwd_flag,
    pickup_location_id,
    dropoff_location_id,
    payment_type,
    fare_amount,
    extra,
    mta_tax,
    tip_amount,
    tolls_amount,
    ehail_fee,
    improvement_surcharge,
    total_amount,
    congestion_surcharge
from trips_unioned
