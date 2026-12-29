"""Do the chosen swaps beat simple alternatives? Replay every day with real arrivals."""

import json
import random
import sys
from pathlib import Path

import pandas as pd

from rotation_guard.model.evaluate import PERIODS
from rotation_guard.simulate.choose import LIMIT, choose
from rotation_guard.simulate.propagate import load_routes, propagate
from rotation_guard.simulate.swaps import expected_arrivals, list_swaps, load_flights, swap_gain


def replay(swaps, routes, real):
    """Minutes saved by these swaps when the aircraft land at their real time."""
    return sum(
        swap_gain(routes[s.flight_a], routes[s.flight_b], real[s.flight_a], real[s.flight_b])
        for s in swaps
    )

def pick_at_random(swaps, dice):
    """Pick ten swaps blindly, with the same rule: one swap per flight."""
    picked, used = [], set()
    for swap in dice.sample(swaps, len(swaps)):
        pair = {swap.flight_a, swap.flight_b}
        if len(picked) < LIMIT and not pair & used:
            picked.append(swap)
            used |= pair
    return picked

def compare(period):
    """Return the minutes saved each day by each strategy."""
    flights, routes = load_flights(*PERIODS[period]), load_routes(*PERIODS[period])
    real = {flight: routes[flight][0].previous_arr for flight in flights["flight_id"]}
    rule = expected_arrivals(flights, routes, use_model=False)
    model = expected_arrivals(flights, routes)
    dice = random.Random(7)
    days = []
    for day, today in flights.groupby("flight_date"):
        swaps = list_swaps(today, routes, model)
        picks = {
            "random": pick_at_random(swaps, dice),
            "rule": choose(list_swaps(today, routes, rule)),
            "model": choose(swaps),
            "perfect": choose(list_swaps(today, routes, real)),
        }
        row = {"day": str(day)[:10], "nothing": 0}
        row |= {name: replay(chosen, routes, real) for name, chosen in picks.items()}
        row["swaps"] = len(picks["model"])
        row["delay"] = sum(sum(propagate(real[x], routes[x])) for x in today["flight_id"])
        days.append(row)
    return pd.DataFrame(days).set_index("day")

if __name__ == "__main__":
    period = sys.argv[1]
    path = Path(f"docs/swaps_{period}.json")
    if period == "test" and path.exists():
        sys.exit("The test months were already opened. Read docs/swaps_test.json.")
    days = compare(period)
    table = days.agg(["mean", "std", "min", "max"]).round(0).astype(int)
    results = {
        "period": period,
        "days": len(days),
        "minutes_saved_per_day": table.to_dict(),
        "days_model_beats_rule": int((days["model"] > days["rule"]).sum()),
        "days_rule_beats_model": int((days["model"] < days["rule"]).sum()),
        "days_model_loses_time": int((days["model"] < 0).sum()),
    }
    path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(table.to_string())
    for name in list(results)[3:]:
        print(f"{name}: {results[name]} of {len(days)}")