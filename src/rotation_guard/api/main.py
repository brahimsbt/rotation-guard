"""Ask questions about one past day: risks, recommended swaps, and your own swap."""

from datetime import UTC, date, datetime
from functools import lru_cache

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from rotation_guard.simulate.choose import choose
from rotation_guard.simulate.propagate import load_routes, propagate
from rotation_guard.simulate.swaps import (
    HOUR,
    SEATS,
    Swap,
    expected_arrivals,
    explain,
    list_swaps,
    load_flights,
    swap_gain,
)

app = FastAPI(title="Rotation Guard", description="Replay of past days. Gains are simulated.")

class SwapRequest(BaseModel):
    """The swap that the user wants to try."""
    day: date
    flight_a: str
    flight_b: str

@lru_cache(maxsize=5)
def load_day(day):
    """Load one day, and keep the last five days in memory."""
    flights = load_flights(day, day)
    if flights.empty:
        raise HTTPException(404, f"No flight to study on {day}.")
    routes = load_routes(day, day)
    return flights, routes, expected_arrivals(flights, routes)

def find_problem(request, flights):
    """Say why a swap is impossible, or return None."""
    origins = dict(zip(flights["flight_id"], flights["origin"]))
    for flight in (request.flight_a, request.flight_b):
        if flight not in origins:
            return f"{flight} does not leave between {HOUR + 1}:00 and {HOUR + 1}:59 UTC."
    if request.flight_a == request.flight_b:
        return "Choose two different flights."
    if origins[request.flight_a] != origins[request.flight_b]:
        return "The two aircraft are not at the same airport."
    return None

@app.get("/days/{day}")
def read_day(day: date):
    """Give the recommended swaps of the day."""
    flights, routes, arrivals = load_day(day)
    swaps = choose(list_swaps(flights, routes, arrivals))
    return {
        "day": day,
        "decision_time_utc": f"{HOUR}:00",
        "flights": len(flights),
        "expected_minutes_saved": round(sum(swap.gain for swap in swaps)),
        "swaps": [
            {
                "flight_a": swap.flight_a,
                "flight_b": swap.flight_b,
                "expected_gain": round(swap.gain),
                "reason": explain(swap, routes, arrivals),
            }
            for swap in sorted(swaps, key=lambda swap: -swap.gain)
        ],
        "warning": SEATS,
    }

@app.get("/days/{day}/risks")
def read_risks(day: date, limit: int = 20):
    """List the flights with the highest risk of a late departure."""
    flights, routes, _ = load_day(day)
    riskiest = flights.sort_values(["risk", "flight_id"], ascending=[False, True]).head(limit)
    return [
        {
            "flight_id": flight.flight_id,
            "tail_number": routes[flight.flight_id][0].tail_number,
            "origin": flight.origin,
            "dest": flight.dest,
            "planned_departure_utc": f"{datetime.fromtimestamp(flight.sched_dep * 60, UTC):%H:%M}",
            "risk": round(flight.risk, 2),
            "predicted_delay": round(flight.predicted_delay),
        }
        for flight in riskiest.itertuples()
    ]

@app.post("/swaps")
def try_swap(request: SwapRequest):
    """Simulate one swap, or refuse it with a reason."""
    flights, routes, arrivals = load_day(request.day)
    problem = find_problem(request, flights)
    if problem:
        raise HTTPException(422, problem)
    a, b = request.flight_a, request.flight_b
    gain = swap_gain(routes[a], routes[b], arrivals[a], arrivals[b])
    return {
        "expected_gain": round(gain),
        "useful": gain > 0,
        "delays_without_swap": {x: round(propagate(arrivals[x], routes[x])[0]) for x in (a, b)},
        "delays_with_swap": {
            a: round(propagate(arrivals[b], routes[a])[0]),
            b: round(propagate(arrivals[a], routes[b])[0]),
        },
        "reason": explain(Swap(a, b, gain), routes, arrivals),
        "warning": SEATS,
    }