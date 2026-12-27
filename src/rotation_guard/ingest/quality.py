"""Check the monthly files and write a short quality report."""

from pathlib import Path

import duckdb

SOURCE = "data/parquet/*.parquet"
REPORT = Path("docs/data_quality.md")

def monthly_report(source=SOURCE):
    """Count flights and problems for each month."""
    return duckdb.sql(f"""
        SELECT FlightDate[1:7] AS period,
            COUNT(*) AS flights,
            COUNT(*) FILTER (WHERE CAST(Cancelled AS DOUBLE) = 1) AS cancelled,
            COUNT(*) FILTER (WHERE CAST(Diverted AS DOUBLE) = 1) AS diverted,
            COUNT(*) FILTER (WHERE Tail_Number IS NULL) AS no_tail_number,
            COUNT(*) FILTER (
                WHERE Tail_Number IS NULL AND CAST(Cancelled AS DOUBLE) = 0
            ) AS flown_without_tail
        FROM '{source}'
        GROUP BY period
        ORDER BY period
    """)


def count_duplicates(source=SOURCE):
    """Count flights that appear more than once."""
    return duckdb.sql(f"""
        SELECT COUNT(*) FROM (
            SELECT 1
            FROM '{source}'
            GROUP BY FlightDate, Reporting_Airline, Flight_Number_Reporting_Airline, Origin, Dest
            HAVING COUNT(*) > 1
        )
    """).fetchall()[0][0]


def to_markdown(table):
    """Turn a DuckDB result into a Markdown table."""
    lines = ["| " + " | ".join(table.columns) + " |", "|" + " --- |" * len(table.columns)]
    for row in table.fetchall():
        lines.append("| " + " | ".join(str(value) for value in row) + " |")
    return "\n".join(lines)


if __name__ == "__main__":
    report = monthly_report()
    report.show()
    duplicates = count_duplicates()
    print(f"Duplicated flights: {duplicates}")
    REPORT.write_text(
        "# Data quality\n\n"
        "Source: US Bureau of Transportation Statistics, November 2025 to October 2026.\n\n"
        f"{to_markdown(report)}\n\n"
        f"Duplicated flights: {duplicates}\n",
        encoding="utf-8",
    )
