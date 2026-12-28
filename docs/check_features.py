"""How many flights can we describe two hours before departure?"""

import duckdb

warehouse = duckdb.connect("data/warehouse.duckdb", read_only=True)

warehouse.sql("""
    SELECT COUNT(*) AS flights,
        ROUND(100 * COUNT(*) / (SELECT COUNT(*) FROM flights), 1) AS share_pct
    FROM features
""").show()

warehouse.sql("""
    SELECT aircraft_status, COUNT(*) AS flights, ROUND(AVG(real_delay), 1) AS average_delay
    FROM features
    WHERE flight_date < '2026-07-01'
    GROUP BY aircraft_status
    ORDER BY average_delay
""").show()