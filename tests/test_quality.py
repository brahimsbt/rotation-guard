import duckdb
import pytest

from rotation_guard.ingest import quality


@pytest.fixture
def flights(tmp_path):
    """Four small flights: one normal, the same one again, two cancelled."""
    path = (tmp_path / "flights.parquet").as_posix()
    duckdb.sql(f"""
        COPY (
            SELECT * FROM (VALUES
                ('2026-10-15', 'WN', '100', 'EUG', 'SAN', 'N1', '0.00', '0.00'),
                ('2026-10-15', 'WN', '100', 'EUG', 'SAN', 'N1', '0.00', '0.00'),
                ('2026-10-15', 'WN', '200', 'SAN', 'COS', 'N2', '1.00', '0.00'),
                ('2026-10-15', 'WN', '300', 'COS', 'LAS', NULL, '1.00', '0.00')
            ) AS t(FlightDate, Reporting_Airline, Flight_Number_Reporting_Airline,
                Origin, Dest, Tail_Number, Cancelled, Diverted)
        ) TO '{path}' (FORMAT parquet)
    """)
    return path

def test_report_counts_each_problem(flights):
    assert quality.monthly_report(flights).fetchall() == [("2026-10", 4, 2, 0, 1, 0)]

def test_duplicate_is_found(flights):
    assert quality.count_duplicates(flights) == 1
