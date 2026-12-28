-- Link every flight to the previous flight of the same aircraft.
WITH linked AS (
    SELECT
        *,
        LAG(flight_date) OVER aircraft AS previous_date,
        LAG(dest) OVER aircraft AS previous_dest,
        LAG(sched_arr) OVER aircraft AS previous_sched_arr,
        LAG(actual_arr) OVER aircraft AS previous_actual_arr
    FROM {{ ref('flights') }}
    WINDOW aircraft AS (PARTITION BY tail_number ORDER BY actual_dep, flight_id)
)

SELECT
    *,
    previous_dest = origin AS is_connected,
    date_diff('minute', previous_sched_arr, sched_dep) AS planned_ground_minutes,
    date_diff('minute', previous_actual_arr, actual_dep) AS actual_ground_minutes
FROM linked