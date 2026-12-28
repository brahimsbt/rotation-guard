"""Is the simple rule better than doing nothing? Validation months only."""

import duckdb

warehouse = duckdb.connect("data/warehouse.duckdb", read_only=True)
PERIOD = "flight_date BETWEEN '2026-07-01' AND '2026-08-31'"

warehouse.sql(f"""
    SELECT COUNT(*) AS flights,
        ROUND(AVG(real_delay), 2) AS error_if_we_say_zero,
        ROUND(AVG(abs(real_delay - predicted_delay)), 2) AS error_of_the_rule
    FROM simple_rule
    WHERE {PERIOD}
""").show()

warehouse.sql(f"""
    SELECT COUNT(*) FILTER (WHERE real_delay >= 15) AS really_late,
        COUNT(*) FILTER (WHERE predicted_delay >= 15) AS alerts,
        COUNT(*) FILTER (WHERE real_delay >= 15 AND predicted_delay >= 15) AS good_alerts
    FROM simple_rule
    WHERE {PERIOD}
""").show()