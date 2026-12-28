-- Diverted flights are missing from the flights table, but they do move aircraft.
SELECT
    Tail_Number AS tail_number,
    CAST(FlightDate AS DATE) AS flight_date,
    replace(Origin, 'PBI', 'DJT') AS origin
FROM read_parquet('../data/parquet/*.parquet')
WHERE CAST(Diverted AS DOUBLE) = 1