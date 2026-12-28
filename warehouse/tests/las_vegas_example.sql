-- The delay computed by hand in Las Vegas must stay equal to 79 minutes.
SELECT s.flight_id, s.predicted_delay
FROM {{ ref('simple_rule') }} AS s
JOIN {{ ref('rotations') }} AS r ON r.flight_id = s.flight_id
WHERE r.tail_number = 'N1776R'
    AND r.origin = 'LAS'
    AND r.flight_date = '2026-10-15'
    AND s.predicted_delay <> 79