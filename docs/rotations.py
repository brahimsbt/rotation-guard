"""How often can we follow an aircraft from one flight to the next?"""

import duckdb

warehouse = duckdb.connect("data/warehouse.duckdb", read_only=True)

warehouse.sql("""
    SELECT COUNT(*) AS linked_flights,
        ROUND(100 * AVG(CAST(is_connected AS INTEGER)), 2) AS connected_pct
    FROM rotations
    WHERE previous_dest IS NOT NULL
""").show()

warehouse.sql("""
    SELECT origin, dest, planned_ground_minutes AS planned, actual_ground_minutes AS actual
    FROM rotations
    WHERE tail_number = 'N1776R' AND flight_date = '2026-10-15'
    ORDER BY actual_dep
""").show()