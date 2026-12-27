"""Why do some flights have no tail number?"""

import duckdb

duckdb.sql("""
    SELECT Cancelled, COUNT(*) AS flights
    FROM 'data/parquet/*.parquet'
    WHERE Tail_Number IS NULL
    GROUP BY Cancelled
""").show()
