"""Why do chains break, and how fast can a late aircraft leave again?"""

import duckdb

warehouse = duckdb.connect("data/warehouse.duckdb", read_only=True)

warehouse.sql("""
    SELECT reason, COUNT(*) AS flights,
        ROUND(100 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS share_pct
    FROM broken_links
    GROUP BY reason
    ORDER BY flights DESC
""").show()

warehouse.sql("""
    SELECT previous_dest, origin, COUNT(*) AS flights
    FROM broken_links
    WHERE reason = 'long gap'
    GROUP BY previous_dest, origin
    ORDER BY flights DESC
    LIMIT 5
""").show()

warehouse.sql("""
    SELECT airport, late_arrivals, minimum_minutes
    FROM minimum_ground
    WHERE airline = 'WN'
    ORDER BY late_arrivals DESC
    LIMIT 10
""").show()
