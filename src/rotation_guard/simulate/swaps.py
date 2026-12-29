"""List the possible aircraft swaps of one airline, at one moment of the day."""

import sys
from itertools import combinations
from typing import NamedTuple

import duckdb
import lightgbm as lgb
import numpy as np

from rotation_guard.model.evaluate import WAREHOUSE
from rotation_guard.model.train import CATEGORIES, FOLDER, prepare
from rotation_guard.simulate.propagate import load_routes, propagate

HOUR = 21 # decision time in UTC, chosen on the validation months
MINIMUM_GAIN = 15 # minutes, a smaller gain is not worth the work
SEATS = "Check the seats: this airline flies aircraft of different sizes."

class Swap(NamedTuple):
    """Two flights that would exchange their aircraft."""
    flight_a: str
    flight_b: str
    gain: float

def load_flights(start, end, airline="WN"):
    """Load the flights that leave one to two hours after the decision, with predictions."""
    with duckdb.connect(WAREHOUSE, read_only=True) as warehouse:
        flights = warehouse.execute(
            """
            SELECT *, epoch(cutoff) / 60 + 120 AS sched_dep
            FROM features
            WHERE airline = ? AND flight_date BETWEEN ? AND ? AND hour_utc = ?
            ORDER BY flight_id
            """,
            [airline, start, end, HOUR + 1],
        ).df()
    if flights.empty:
        return flights
    delay_model = lgb.Booster(model_file=FOLDER / "delay.txt")
    risk_model = lgb.Booster(model_file=FOLDER / "risk.txt")
    inputs = prepare(flights, dict(zip(CATEGORIES, risk_model.pandas_categorical)))
    flights["predicted_delay"] = delay_model.predict(inputs).clip(min=0)
    flights["risk"] = risk_model.predict(inputs)
    return flights

def expected_arrivals(flights, routes, use_model=True):
    """When should each aircraft land? Use the last known delay, then the model."""
    rule = flights["sched_dep"] - flights["planned_ground"] + flights["known_delay"]
    if use_model:
        minimum = np.array([routes[x][0].minimum_ground for x in flights["flight_id"]])
        model = flights["sched_dep"] + flights["predicted_delay"] - minimum
        rule = rule.where(flights["predicted_delay"] < 5, np.maximum(rule, model))
    return dict(zip(flights["flight_id"], rule))

def swap_gain(route_a, route_b, arrival_a, arrival_b):
    """Delay minutes without the swap, minus delay minutes with the swap."""
    without = sum(propagate(arrival_a, route_a)) + sum(propagate(arrival_b, route_b))
    after = sum(propagate(arrival_b, route_a)) + sum(propagate(arrival_a, route_b))
    return without - after

def list_swaps(flights, routes, arrivals):
    """Try every pair of flights that leave from the same airport on the same day."""
    swaps = []
    for _, group in flights.groupby(["flight_date", "origin"]):
        for a, b in combinations(group["flight_id"], 2):
            gain = swap_gain(routes[a], routes[b], arrivals[a], arrivals[b])
            swaps.append(Swap(a, b, gain))
    return swaps

def explain(swap, routes, arrivals):
    """Say in one sentence why this swap helps."""
    late, spare = sorted(
        (routes[swap.flight_a][0], routes[swap.flight_b][0]),
        key=lambda leg: propagate(arrivals[leg.flight_id], [leg])[0],
        reverse=True,
    )
    delay = propagate(arrivals[late.flight_id], [late])[0]
    return (
        f"{late.tail_number} should leave {late.origin} for {late.dest} {delay:.0f} min late. "
        f"{spare.tail_number} can take this flight. Expected gain: {swap.gain:.0f} min."
    )

if __name__ == "__main__":
    day = sys.argv[1]
    flights, routes = load_flights(day, day), load_routes(day, day)
    arrivals = expected_arrivals(flights, routes)
    swaps = list_swaps(flights, routes, arrivals)
    useful = sorted((s for s in swaps if s.gain >= MINIMUM_GAIN), key=lambda s: -s.gain)
    print(f"Flights: {len(flights)}, possible swaps: {len(swaps)}, useful: {len(useful)}")
    for swap in useful[:5]:
        print("-", explain(swap, routes, arrivals))
    print(SEATS)