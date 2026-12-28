-- Every input must be known two hours before the planned departure.
SELECT flight_id
FROM {{ ref('features') }}
WHERE known_since > cutoff
    OR airport_known_since > cutoff