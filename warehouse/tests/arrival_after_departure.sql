-- This test fails if a flight lands before it takes off.
SELECT flight_id
FROM {{ ref('flights') }}
WHERE actual_arr <= actual_dep