-- Predict a departure delay from the late arrival of the same aircraft.
WITH slack AS (
    SELECT
        r.*,
        date_diff('minute', previous_sched_arr, previous_actual_arr) AS arrival_delay,
        greatest(0, planned_ground_minutes - coalesce(m.minimum_minutes, 36)) AS slack_minutes
    FROM {{ ref('rotations') }} AS r
    LEFT JOIN {{ ref('minimum_ground') }} AS m
        ON m.airline = r.airline AND m.airport = r.origin
)

SELECT
    flight_id,
    flight_date,
    airline,
    greatest(0, date_diff('minute', sched_dep, actual_dep)) AS real_delay,
    CASE
        WHEN is_connected AND planned_ground_minutes >= 0
            THEN greatest(0, arrival_delay - slack_minutes)
        ELSE 0
    END AS predicted_delay
FROM slack