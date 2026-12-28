"""Write small summary tables that Power BI can open quickly."""

from pathlib import Path

import duckdb

FOLDER = Path("data/powerbi")

# Local departure hour comes from the original files, where times are local.
DEPARTURES = """
    SELECT CAST(FlightDate AS DATE) AS flight_date,
        Reporting_Airline AS airline,
        replace(Origin, 'PBI', 'DJT') AS airport,
        CAST(CRSDepTime[1:2] AS INTEGER) % 24 AS local_hour,
        COUNT(*) AS flights,
        COUNT(*) FILTER (WHERE CAST(DepDelay AS DOUBLE) >= 15) AS late_flights,
        SUM(greatest(0, CAST(DepDelay AS DOUBLE))) AS delay_minutes
    FROM 'data/parquet/*.parquet'
    WHERE ArrDelay IS NOT NULL
    GROUP BY ALL
"""

CAUSES = """
    SELECT CAST(FlightDate AS DATE) AS flight_date,
        Reporting_Airline AS airline,
        cause,
        SUM(CAST(minutes AS DOUBLE)) AS minutes
    FROM (
        UNPIVOT (
            SELECT FlightDate, Reporting_Airline, LateAircraftDelay, CarrierDelay,
                NASDelay, WeatherDelay, SecurityDelay
            FROM 'data/parquet/*.parquet'
        )
        ON LateAircraftDelay, CarrierDelay, NASDelay, WeatherDelay, SecurityDelay
        INTO NAME cause VALUE minutes
    )
    GROUP BY ALL
"""
if __name__ == "__main__":
    FOLDER.mkdir(parents=True, exist_ok=True)
    for name, query in {"departures": DEPARTURES, "causes": CAUSES}.items():
        path = FOLDER / f"{name}.parquet"
        duckdb.sql(query).write_parquet(path.as_posix())
        rows = duckdb.sql(f"SELECT COUNT(*) FROM '{path.as_posix()}'").fetchall()[0][0]
        print(f"{name}: {rows} rows, {path.stat().st_size / 1e6:.1f} MB")