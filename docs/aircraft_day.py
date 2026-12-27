"""Follow one aircraft with a single clock."""

import duckdb

duckdb.sql("""
    SELECT origin, dest, sched_dep, actual_dep, actual_arr
    FROM 'data/flights_utc.parquet'
    WHERE flight_date = '2026-10-15' AND tail_number = 'N1776R'
    ORDER BY actual_dep
""").show()