from datetime import datetime

import duckdb
import pytest

from rotation_guard.ingest import utc

# Real flights: date, origin, dest, planned departure and arrival, duration, two delays.
FLIGHTS = """
    ('2026-10-15', 'LAS', 'RNO', '2155', '2325', '90.00', '77.00', '74.00'),
    ('2026-01-10', 'PHX', 'DEN', '0705', '0850', '105.00', '28.00', '34.00'),
    ('2026-07-10', 'PHX', 'DEN', '0705', '0950', '105.00', '-6.00', '-19.00'),
    ('2026-07-10', 'GUM', 'HNL', '0705', '1815', '430.00', '-4.00', '-9.00')
"""

@pytest.fixture
def times(tmp_path):
    path = (tmp_path / "flights.parquet").as_posix()
    duckdb.sql(f"""
        COPY (
            SELECT *, 'WN' AS Reporting_Airline, 'N1' AS Tail_Number,
                '1' AS Flight_Number_Reporting_Airline
            FROM (VALUES {FLIGHTS}) AS t(FlightDate, Origin, Dest, CRSDepTime,
                CRSArrTime, CRSElapsedTime, DepDelay, ArrDelay)
        ) TO '{path}' (FORMAT parquet)
    """)
    rows = utc.flights_utc(path).fetchall()
    return {(str(row[0]), row[3]): row[5:10] for row in rows}


def test_flight_that_leaves_before_midnight_and_lands_after(times):
    assert times["2026-10-15", "LAS"] == (
        datetime(2026, 10, 16, 4, 55),
        datetime(2026, 10, 16, 6, 25),
        datetime(2026, 10, 16, 6, 12),
        datetime(2026, 10, 16, 7, 39),
        True,
    )

def test_phoenix_keeps_the_same_time_all_year(times):
    assert times["2026-01-10", "PHX"][0].hour == 14
    assert times["2026-07-10", "PHX"][0].hour == 14

def test_flight_that_lands_the_day_before_it_left(times):
    assert times["2026-07-10", "GUM"][0] == datetime(2026, 7, 9, 21, 5)
    assert times["2026-07-10", "GUM"][4] is True