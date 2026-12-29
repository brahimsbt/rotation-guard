"""Choose the best swaps of the day with OR-Tools."""

from collections import defaultdict

from ortools.sat.python import cp_model

from rotation_guard.simulate.swaps import MINIMUM_GAIN

LIMIT = 10 # swaps per day

def choose(swaps, limit=LIMIT):
    """Pick at most `limit` swaps with the largest total gain, one swap per flight."""
    swaps = [swap for swap in swaps if swap.gain >= MINIMUM_GAIN]
    model = cp_model.CpModel()
    picked = [model.new_bool_var(f"swap_{i}") for i in range(len(swaps))]
    by_flight = defaultdict(list)
    for swap, choice in zip(swaps, picked):
        by_flight[swap.flight_a].append(choice)
        by_flight[swap.flight_b].append(choice)
    for choices in by_flight.values():
        model.add(sum(choices) <= 1)
    model.add(sum(picked) <= limit)
    # OR-Tools needs whole numbers, so the gains are in hundredths of a minute.
    model.maximize(sum(round(s.gain * 100) * p for s, p in zip(swaps, picked)))

    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 1 # same answer at every run
    if solver.solve(model) != cp_model.OPTIMAL:
        raise RuntimeError("No optimal answer")
    return [swap for swap, choice in zip(swaps, picked) if solver.value(choice)]