-- How fast can a late aircraft leave again? Training months only.
SELECT
    airline,
    origin AS airport,
    COUNT(*) AS late_arrivals,
    quantile_cont(actual_ground_minutes, 0.10) AS minimum_minutes
FROM {{ ref('rotations') }}
WHERE is_connected
    AND flight_date < '2026-07-01'
    AND actual_ground_minutes BETWEEN 10 AND 180
    AND date_diff('minute', previous_sched_arr, previous_actual_arr) >= 15
GROUP BY airline, origin
HAVING COUNT(*) >= 100