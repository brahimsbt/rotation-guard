"""One place to split the data and to score every prediction the same way."""

import duckdb
from sklearn.metrics import average_precision_score, mean_absolute_error

WAREHOUSE = "data/warehouse.duckdb"
LATE = 15 # minutes

PERIODS = {
    "train": ("2025-11-01", "2026-06-30"),
    "validation": ("2026-07-01", "2026-08-31"),
    "test": ("2026-09-01", "2026-10-31"),
}


def load(period):
    """Load the features of one period."""
    start, end = PERIODS[period]
    with duckdb.connect(WAREHOUSE, read_only=True) as warehouse:
        return warehouse.sql(f"""
            SELECT * FROM features
            WHERE flight_date BETWEEN '{start}' AND '{end}'
            ORDER BY flight_id
        """).df()

def simple_rule(flights):
    """Predict with the last known delay, minus the time that can be recovered."""
    return (flights["known_delay"] - flights["slack_minutes"]).clip(lower=0)

def score(real_delay, prediction, risk=None):
    """Return the average error in minutes and the quality of late-flight ranking."""
    if risk is None:
        risk = prediction
    return {
        "error_minutes": round(mean_absolute_error(real_delay, prediction), 2),
        "pr_auc": round(average_precision_score(real_delay >= LATE, risk), 3),
    }


if __name__ == "__main__":
    flights = load("validation")
    real = flights["real_delay"]
    print(f"Flights: {len(flights)}, really late: {(real >= LATE).mean():.1%}")
    print("Always zero:", score(real, real * 0))
    print("Simple rule:", score(real, simple_rule(flights)))