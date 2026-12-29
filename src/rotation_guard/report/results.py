"""Write the simulation results that Power BI shows on its second page."""

import duckdb

from rotation_guard.model.evaluate import PERIODS
from rotation_guard.report.export import FOLDER
from rotation_guard.simulate import check, compare
from rotation_guard.simulate.propagate import load_routes

NAMES = {
    "nothing": "No action",
    "random": "Random swaps",
    "rule": "Simple rule",
    "model": "Model",
    "perfect": "Perfect information",
}

def swap_days():
    """One row per day and per strategy, on the test months."""
    days = compare.compare("test").reset_index()
    table = days.melt("day", list(NAMES), var_name="strategy", value_name="minutes_saved")
    table["strategy"] = table["strategy"].map(NAMES)
    table["day"] = table["day"].astype("datetime64[us]")
    return table

def propagation():
    """Average delay of the next four flights, simulated and observed."""
    late = check.compare(load_routes(*PERIODS["validation"]))
    means = late.groupby("ahead")[["observed", "simulated"]].mean().reset_index()
    table = means.melt("ahead", var_name="series", value_name="delay_minutes")
    table["series"] = table["series"].str.capitalize()
    return table

if __name__ == "__main__":
    FOLDER.mkdir(parents=True, exist_ok=True)
    for name, table in {"swap_days": swap_days(), "propagation": propagation()}.items():
        path = FOLDER / f"{name}.parquet"
        duckdb.from_df(table).write_parquet(path.as_posix())
        print(f"{name}: {len(table)} rows")