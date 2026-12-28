"""Judge the frozen models. The test months must be opened only once."""

import json
import sys
from pathlib import Path

import lightgbm as lgb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from rotation_guard.model.evaluate import LATE, load, score, simple_rule
from rotation_guard.model.train import CATEGORIES, FOLDER, prepare

ALERT = 0.5 # chosen before opening the test months


def alert_quality(late, alert):
    """Return the share of good alerts, and the share of late flights that we found."""
    good = float((late & alert).sum())
    return {
        "precision": round(good / int(alert.sum()), 3),
        "recall": round(good / int(late.sum()), 3),
}

def calibration(late, risk):
    """Compare the predicted risk with what really happened, in ten groups."""
    group = (risk * 10).astype(int).clip(max=9)
    return [
        (round(float(risk[group == g].mean()), 3), round(float(late[group == g].mean()), 3))
        for g in range(10)
        if (group == g).any()
    ]

def draw(points, path):
    """Draw the calibration chart. A perfect model follows the grey line."""
    figure, axis = plt.subplots(figsize=(6, 5))
    axis.plot([0, 1], [0, 1], color="0.7", linestyle="--")
    axis.plot(*zip(*points), color="#1f6feb", marker="o")
    axis.set(xlabel="Predicted risk of a late departure", ylabel="Share really late")
    axis.set_title("When the model says 70%, how often is it true?", loc="left")
    axis.spines[["top", "right"]].set_visible(False)
    figure.savefig(path, dpi=150, bbox_inches="tight")

def judge(period):
    """Score the rule and the models on one period."""
    flights = load(period)
    delay_model = lgb.Booster(model_file=FOLDER / "delay.txt")
    risk_model = lgb.Booster(model_file=FOLDER / "risk.txt")
    inputs = prepare(flights, dict(zip(CATEGORIES, risk_model.pandas_categorical)))
    risk = risk_model.predict(inputs)
    rule, real = simple_rule(flights), flights["real_delay"]
    late = (real >= LATE).to_numpy()
    return {
        "period": period,
        "flights": len(flights),
        "always_zero": score(real, real * 0),
        "rule": score(real, rule) | alert_quality(late, (rule >= LATE).to_numpy()),
        "model": score(real, delay_model.predict(inputs).clip(min=0), risk)
        | alert_quality(late, risk >= ALERT),
        "calibration": calibration(late, risk),
    }

if __name__ == "__main__":
    period = sys.argv[1]
    path = Path(f"docs/results_{period}.json")
    if period == "test" and path.exists():
        sys.exit("The test months were already opened. Read docs/results_test.json.")
    results = judge(period)
    path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    draw(results["calibration"], f"docs/calibration_{period}.png")
    for name, value in results.items():
        print(f"{name}: {value}")