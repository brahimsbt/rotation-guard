"""Follow a delay from one flight to the next. All times are in minutes."""

from typing import NamedTuple

import duckdb

from rotation_guard.model.evaluate import WAREHOUSE


class Leg(NamedTuple):
    """One flight of one aircraft."""

    flight_id: str
    tail_number: str
    origin: str
    dest: str
    sched_dep: float
    sched_arr: float
    actual_dep: float
    actual_arr: float
    previous_arr: float | None
    minimum_ground: float
    linked: bool

def propagate(arrival, legs):
    """Return the departure delay of each leg, for an aircraft that lands at `arrival`."""
    delays = []
    for leg in legs:
        departure = max(leg.sched_dep, arrival + leg.minimum_ground)
        delays.append(departure - leg.sched_dep)
        arrival = departure + (leg.sched_arr - leg.sched_dep)
    return delays

def build_routes(legs):
    """For each flight, list this flight and the next ones of the same aircraft that day."""
    routes, route = {}, []
    for leg in reversed(legs):
        next_is_linked = bool(route) and route[0].linked
        route = [leg] + (route if next_is_linked else [])
        routes[leg.flight_id] = route
    return routes

def load_routes(start, end, airline="WN"):
    """Read the flights of one airline and build the route that follows each flight."""
    with duckdb.connect(WAREHOUSE, read_only=True) as warehouse:
        rows = warehouse.execute(
            """
            SELECT flight_id, tail_number, origin, dest,
            epoch(sched_dep) / 60, epoch(sched_arr) / 60,
            epoch(actual_dep) / 60, epoch(actual_arr) / 60,
            epoch(previous_arr) / 60, minimum_ground, linked
            FROM legs
            WHERE airline = ? AND flight_date BETWEEN ? AND ?
            ORDER BY tail_number, flight_date, sched_dep, flight_id
            """,
            [airline, start, end],
        ).fetchall()
    return build_routes([Leg(*row) for row in rows])