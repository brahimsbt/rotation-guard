-- One row per flight, ready for the simulator, in the planned order.
SELECT
    f.*,
    coalesce(m.minimum_minutes, 36) AS minimum_ground,
    LAG(f.actual_arr) OVER aircraft AS previous_arr,
    coalesce(LAG(f.dest) OVER aircraft_day = f.origin, false) AS linked
FROM {{ ref('flights') }} AS f
LEFT JOIN {{ ref('minimum_ground') }} AS m
    ON m.airline = f.airline AND m.airport = f.origin
WINDOW
    aircraft AS (PARTITION BY f.tail_number ORDER BY f.sched_dep, f.flight_id),
    aircraft_day AS (
        PARTITION BY f.tail_number, f.flight_date ORDER BY f.sched_dep, f.flight_id
)