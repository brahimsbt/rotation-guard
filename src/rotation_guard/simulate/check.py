"""Is the simulator close to reality? Compare it with real delays, without any swap."""

import pandas as pd

from rotation_guard.model.evaluate import PERIODS
from rotation_guard.simulate.propagate import load_routes, propagate

START = 30 # follow only the aircraft that land at least 30 minutes late

def compare(routes):
    """Follow every late aircraft over its next four flights."""
    rows = []
    for first, *following in routes.values():
        late = first.actual_arr - first.sched_arr
        if late < START:
            continue
        simulated = propagate(first.actual_arr, following[:4])
        for ahead, (leg, delay) in enumerate(zip(following, simulated), start=1):
            observed = max(0, leg.actual_dep - leg.sched_dep)
            rows.append((ahead, delay, observed, abs(delay - observed), abs(late - observed)))
    columns = ["ahead", "simulated", "observed", "error", "error_same_delay"]
    return pd.DataFrame(rows, columns=columns)

if __name__ == "__main__":
    result = compare(load_routes(*PERIODS["validation"]))
    table = result.groupby("ahead").mean().round(1)
    table.insert(0, "flights", result.groupby("ahead").size())
    print(table.to_string())
    print("Average error:", round(result["error"].mean(), 1), "minutes")
    print("If the delay never changed:", round(result["error_same_delay"].mean(), 1), "minutes")