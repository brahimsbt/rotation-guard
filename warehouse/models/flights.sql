-- One clean row per completed flight, with a single code for Palm Beach.
SELECT
    concat_ws('-', flight_date, airline, flight_number, origin, dest) AS flight_id,
    CAST(flight_date AS DATE) AS flight_date,
    airline,
    tail_number,
    replace(origin, 'PBI', 'DJT') AS origin,
    replace(dest, 'PBI', 'DJT') AS dest,
    sched_dep,
    sched_arr,
    actual_dep,
    actual_arr
FROM read_parquet('../data/flights_utc.parquet')
WHERE time_ok