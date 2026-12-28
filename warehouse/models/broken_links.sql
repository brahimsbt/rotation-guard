-- Explain why an aircraft does not leave from where it last arrived.
SELECT
    flight_id,
    airline,
    previous_dest,
    origin,
    actual_ground_minutes,
    CASE
        WHEN EXISTS (
            SELECT 1
            FROM {{ ref('diversions') }} AS d
            WHERE d.tail_number = r.tail_number
                AND d.origin = r.previous_dest
                AND d.flight_date BETWEEN r.previous_date AND r.flight_date
        ) THEN 'diverted flight'
        WHEN actual_ground_minutes < 0 THEN 'conflicting times'
        WHEN actual_ground_minutes >= 180 THEN 'long gap'
        ELSE 'short gap'
    END AS reason
FROM {{ ref('rotations') }} AS r
WHERE NOT is_connected