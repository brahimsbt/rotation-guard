-- What did we know about each flight two hours before its planned departure?
WITH planned AS (
    -- Planned order, not real order: the real order depends on the delays.
    SELECT
        f.*,
        sched_dep - INTERVAL 2 HOUR AS cutoff,
        LAG(dest) OVER w AS dest_1,
        LAG(sched_dep) OVER w AS sched_dep_1,
        LAG(sched_arr) OVER w AS sched_arr_1,
        LAG(actual_dep) OVER w AS actual_dep_1,
        LAG(actual_arr) OVER w AS actual_arr_1
    FROM {{ ref('flights') }} AS f
    WINDOW w AS (PARTITION BY tail_number ORDER BY sched_dep, flight_id)
),

airport_hours AS (
    -- Average delay of the flights that really left each airport, hour by hour.
    SELECT
        origin,
        date_trunc('hour', actual_dep) AS hour_start,
        AVG(greatest(0, date_diff('minute', sched_dep, actual_dep))) AS airport_delay
    FROM {{ ref('flights') }}
    GROUP BY ALL
)

SELECT
    p.flight_id,
    p.flight_date,
    p.airline,
    p.origin,
    p.dest,
    cutoff,
    date_diff('minute', sched_arr_1, sched_dep) AS planned_ground,
    greatest(0, planned_ground - coalesce(m.minimum_minutes, 36)) AS slack_minutes,
    date_diff('minute', sched_dep, sched_arr) AS planned_duration,
    hour(sched_dep) AS hour_utc,
    dayofweek(p.flight_date) AS day_of_week,
    CASE
        WHEN actual_arr_1 <= cutoff THEN 'landed'
        WHEN actual_dep_1 <= cutoff THEN 'flying'
        ELSE 'not departed'
    END AS aircraft_status,
    CASE
        WHEN actual_arr_1 <= cutoff THEN date_diff('minute', sched_arr_1, actual_arr_1)
        WHEN actual_dep_1 <= cutoff THEN date_diff('minute', sched_dep_1, actual_dep_1)
        ELSE greatest(0, date_diff('minute', sched_dep_1, cutoff))
    END AS known_delay,
    CASE
        WHEN actual_arr_1 <= cutoff THEN actual_arr_1
        WHEN actual_dep_1 <= cutoff THEN actual_dep_1
        ELSE cutoff
    END AS known_since,
    a.hour_start + INTERVAL 1 HOUR AS airport_known_since,
    coalesce(a.airport_delay, 0) AS airport_delay,
    greatest(0, date_diff('minute', sched_dep, actual_dep)) AS real_delay
FROM planned AS p
LEFT JOIN {{ ref('minimum_ground') }} AS m
    ON m.airline = p.airline AND m.airport = p.origin
LEFT JOIN airport_hours AS a
    ON a.origin = p.origin
    AND a.hour_start = date_trunc('hour', cutoff) - INTERVAL 1 HOUR
WHERE dest_1 = p.origin
    -- A shorter stop was never planned: the aircraft was swapped at the last minute.
    AND planned_ground >= 25