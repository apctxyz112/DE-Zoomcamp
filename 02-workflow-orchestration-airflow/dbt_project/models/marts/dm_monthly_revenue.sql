{{ config(materialized='table') }}

with trips as (
    select * from {{ ref('fct_taxi_trips') }}
)

select
    service_type,
    date_trunc('month', pickup_datetime) as revenue_month,
    count(*) as total_trips,
    sum(passenger_count) as total_passengers,
    round(avg(trip_distance), 2) as avg_trip_distance,
    round(sum(fare_amount), 2) as total_fare_amount,
    round(sum(tip_amount), 2) as total_tip_amount,
    round(sum(tolls_amount), 2) as total_tolls_amount,
    round(sum(total_amount), 2) as total_revenue
from trips
group by 1, 2
order by 2 desc, 1 asc
