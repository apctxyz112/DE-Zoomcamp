{{ config(materialized='view') }}

with source as (
    select *
    from {{ source('nyc_taxi_raw', 'green_tripdata') }}
    where vendorid is not null
),

renamed as (
    select
        unique_row_id,
        filename,
        'green' as service_type,
        cast(vendorid as varchar) as vendor_id,
        cast(lpep_pickup_datetime as timestamp_ntz) as pickup_datetime,
        cast(lpep_dropoff_datetime as timestamp_ntz) as dropoff_datetime,
        cast(passenger_count as integer) as passenger_count,
        cast(trip_distance as number(18, 4)) as trip_distance,
        cast(ratecodeid as varchar) as ratecode_id,
        cast(store_and_fwd_flag as varchar) as store_and_fwd_flag,
        cast(pulocationid as varchar) as pickup_location_id,
        cast(dolocationid as varchar) as dropoff_location_id,
        cast(payment_type as integer) as payment_type,
        cast(fare_amount as number(18, 2)) as fare_amount,
        cast(extra as number(18, 2)) as extra,
        cast(mta_tax as number(18, 2)) as mta_tax,
        cast(tip_amount as number(18, 2)) as tip_amount,
        cast(tolls_amount as number(18, 2)) as tolls_amount,
        cast(ehail_fee as number(18, 2)) as ehail_fee,
        cast(improvement_surcharge as number(18, 2)) as improvement_surcharge,
        cast(total_amount as number(18, 2)) as total_amount,
        cast(congestion_surcharge as number(18, 2)) as congestion_surcharge
    from source
)

select * from renamed
