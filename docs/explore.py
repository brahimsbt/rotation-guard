"""First look at the October 2026 flights."""


import duckdb

FLIGHTS = "read_csv('data/october.csv', all_varchar=true, null_padding=true)"

# 1. How many flights and airlines are in the file?
duckdb.sql(f"""
    SELECT COUNT(*) AS flights,
        COUNT(DISTINCT Reporting_Airline) AS airlines
    FROM {FLIGHTS}
""").show()

# 2. How many flights does each airline operate?
duckdb.sql(f"""
    SELECT Reporting_Airline, COUNT(*) AS flights
    FROM {FLIGHTS}
    GROUP BY Reporting_Airline
    ORDER BY flights DESC
""").show()

# 3. What share of flights is cancelled?
duckdb.sql(f"""
    SELECT ROUND(100 * AVG(CAST(Cancelled AS DOUBLE)), 2) AS cancelled_pct
    FROM {FLIGHTS}
""").show()

# 4. Which ten airports have the most departures?
duckdb.sql(f"""
    SELECT Origin, COUNT(*) AS departures
    FROM {FLIGHTS}
    GROUP BY Origin
    ORDER BY departures DESC
    LIMIT 10
""").show()

# 5. What does one Southwest aircraft do on October 15? Times are local.
duckdb.sql(f"""
    SELECT Origin, Dest, CRSDepTime, DepTime, DepDelay, ArrDelay
    FROM {FLIGHTS}
    WHERE FlightDate = '2026-10-15'
    AND Tail_Number = 'N1776R'
    ORDER BY CRSDepTime
""").show()