"""Convert every flight to UTC, the only clock shared by all airports."""

import airportsdata
import duckdb

SOURCE = "data/parquet/*.parquet"
TARGET = "data/flights_utc.parquet"

# Palm Beach changed its code from PBI to DJT in 2026. Older files still say PBI.
RENAMED = {"PBI": "America/New_York"}

def load_zones():
    """Create a table with the time zone of each airport."""
    zones = {code: airport["tz"] for code, airport in airportsdata.load("IATA").items()}
    zones.update(RENAMED)
    duckdb.sql("CREATE OR REPLACE TABLE zones (code VARCHAR, tz VARCHAR)")
    duckdb.executemany("INSERT INTO zones VALUES (?, ?)", list(zones.items()))

def minutes(column):
    """SQL: read a column of text as a number of minutes."""
    return f"to_minutes(CAST(CAST({column} AS DOUBLE) AS INTEGER))"

def flights_utc(source=SOURCE):
    """Return completed flights with their four times in UTC."""
    load_zones()
    return duckdb.sql(f"""
        WITH local AS (
            SELECT f.*, d.tz AS dest_tz, o.tz AS origin_tz,
                CAST(FlightDate AS TIMESTAMP)
                    + to_hours(CAST(CRSDepTime[1:2] AS INTEGER))
                    + to_minutes(CAST(CRSDepTime[3:4] AS INTEGER)) AS local_dep
            FROM '{source}' AS f
            JOIN zones AS o ON f.Origin = o.code
            JOIN zones AS d ON f.Dest = d.code
            WHERE ArrDelay IS NOT NULL
        ),
        planned AS (
            SELECT *, timezone('UTC', timezone(origin_tz, local_dep)) AS sched_dep,
                sched_dep + {minutes("CRSElapsedTime")} AS sched_arr
            FROM local
        )
        SELECT FlightDate AS flight_date, Reporting_Airline AS airline,
            Tail_Number AS tail_number, Origin AS origin, Dest AS dest,
            sched_dep, sched_arr,
            sched_dep + {minutes("DepDelay")} AS actual_dep,
            sched_arr + {minutes("ArrDelay")} AS actual_arr,
            strftime(timezone(dest_tz, timezone('UTC', sched_arr)), '%H%M')
                = replace(CRSArrTime, '2400', '0000') AS time_ok,
            Flight_Number_Reporting_Airline AS flight_number
        FROM planned
    """)

if __name__ == "__main__":
    flights_utc().write_parquet(TARGET)
    duckdb.sql(f"""
        SELECT COUNT(*) AS flights, COUNT(*) FILTER (WHERE NOT time_ok) AS wrong_times
        FROM '{TARGET}'
    """).show()