"""Prepare the five days of the public demo, so the app needs no database and no model."""

import json
from datetime import UTC, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import airportsdata

from rotation_guard.simulate.choose import choose
from rotation_guard.simulate.propagate import load_routes, propagate
from rotation_guard.simulate.swaps import (
    HOUR,
    SEATS,
    expected_arrivals,
    explain,
    list_swaps,
    load_flights,
    swap_gain,
)

FOLDER = Path("app/days")
DAYS = {
    "2026-09-17": "The best day of the test",
    "2026-10-14": "A typical day",
    "2026-10-11": "A day with many delays",
    "2026-10-08": "A day when the tool missed the best swaps",
    "2026-09-01": "A day when the tool lost time",
}
AIRPORTS = airportsdata.load("IATA")

def local_time(minutes, airport):
    """Turn UTC minutes into the local time of the airport."""
    zone = AIRPORTS[airport]["tz"]
    return f"{datetime.fromtimestamp(minutes * 60, UTC).astimezone(ZoneInfo(zone)):%H:%M}"

def rounded(delays):
    """Whole minutes are enough on a screen."""
    return [round(delay) for delay in delays]

def describe_flight(flight, route, arrival):
    """Everything the app shows about one flight."""
    leg = route[0]
    number = leg.flight_id.split("-")[4]
    return {
        "name": f"WN {number} {leg.origin}-{leg.dest}",
        "aircraft": leg.tail_number,
        "origin": leg.origin,
        "departure": local_time(leg.sched_dep, leg.origin),
        "risk": round(flight.risk, 2),
        "route": [f"{x.origin}-{x.dest}" for x in route],
        "delays": rounded(propagate(arrival, route)),
    }

def describe_swap(swap, routes, expected):
    """The expected gain, then the gain with the real arrival times."""
    a, b = swap.flight_a, swap.flight_b
    replayed = swap_gain(routes[a], routes[b], routes[a][0].previous_arr, routes[b][0].previous_arr)
    return {
        "flights": [a, b],
        "expected": round(swap.gain),
        "replayed": round(replayed),
        "delays": [
            rounded(propagate(expected[b], routes[a])),
            rounded(propagate(expected[a], routes[b])),
        ],
        "reason": explain(swap, routes, expected),
    }

def prepare_day(day, label):
    """Compute one day completely: every flight and every possible swap."""
    flights, routes = load_flights(day, day), load_routes(day, day)
    expected = expected_arrivals(flights, routes)
    swaps = list_swaps(flights, routes, expected)
    chosen = sorted(choose(swaps), key=lambda swap: -swap.gain)
    return {
        "day": day,
        "label": label,
        "decision_time": f"{HOUR}:00 UTC",
        "warning": SEATS,
        "flights": {
            x.flight_id: describe_flight(x, routes[x.flight_id], expected[x.flight_id])
            for x in flights.itertuples()
        },
        "swaps": [describe_swap(swap, routes, expected) for swap in swaps],
        "chosen": [[swap.flight_a, swap.flight_b] for swap in chosen],
    }

if __name__ == "__main__":
    FOLDER.mkdir(parents=True, exist_ok=True)
    for day, label in DAYS.items():
        content = prepare_day(day, label)
        path = FOLDER / f"{day}.json"
        path.write_text(json.dumps(content), encoding="utf-8")
        print(f"{day}: {len(content['flights'])} flights, {path.stat().st_size / 1000:.0f} kB")

