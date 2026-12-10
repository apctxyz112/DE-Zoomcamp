#!/usr/bin/env python
# coding: utf-8

import click
import pandas as pd
from sqlalchemy import create_engine
from tqdm.auto import tqdm

dtype = {
    "VendorID": "Int64",
    "passenger_count": "Int64",
    "trip_distance": "float64",
    "RatecodeID": "Int64",
    "store_and_fwd_flag": "string",
    "PULocationID": "Int64",
    "DOLocationID": "Int64",
    "payment_type": "Int64",
    "fare_amount": "float64",
    "extra": "float64",
    "mta_tax": "float64",
    "tip_amount": "float64",
    "tolls_amount": "float64",
    "improvement_surcharge": "float64",
    "total_amount": "float64",
    "congestion_surcharge": "float64"
}

parse_dates = [
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime"
]


@click.command()
@click.option('--pg-user', default='root', help='Tên người dùng PostgreSQL')
@click.option('--pg-pass', default='root', help='Mật khẩu PostgreSQL')
@click.option('--pg-host', default='localhost', help='Máy chủ PostgreSQL')
@click.option('--pg-port', default=5432, type=int, help='Cổng PostgreSQL')
@click.option('--pg-db', default='ny_taxi', help='Tên cơ sở dữ liệu PostgreSQL')
@click.option('--year', default=2021, type=int, help='Năm dữ liệu')
@click.option('--month', default=1, type=int, help='Tháng dữ liệu')
@click.option('--target-table', default='yellow_taxi_data', help='Tên bảng đích')
@click.option('--chunksize', default=100000, type=int, help='Số dòng mỗi lô khi đọc CSV')
def run(pg_user, pg_pass, pg_host, pg_port, pg_db, year, month, target_table, chunksize):
    """Nạp dữ liệu NYC Taxi vào PostgreSQL."""
    prefix = 'https://github.com/DataTalksClub/nyc-tlc-data/releases/download/yellow'
    url = f'{prefix}/yellow_tripdata_{year}-{month:02d}.csv.gz'

    engine = create_engine(f'postgresql+psycopg2://{pg_user}:{pg_pass}@{pg_host}:{pg_port}/{pg_db}')

    df_iter = pd.read_csv(
        url,
        dtype=dtype,
        parse_dates=parse_dates,
        iterator=True,
        chunksize=chunksize,
    )

    first = True

    for df_chunk in tqdm(df_iter):
        if first:
            df_chunk.head(0).to_sql(
                name=target_table,
                con=engine,
                if_exists='replace'
            )
            first = False

        df_chunk.to_sql(
            name=target_table,
            con=engine,
            if_exists='append'
        )

if __name__ == '__main__':
    run()
