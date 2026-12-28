"""Train one model for the delay and one model for the risk of being late."""

from pathlib import Path

import lightgbm as lgb

from rotation_guard.model.evaluate import LATE, load, score, simple_rule

FOLDER = Path("data/models")

CATEGORIES = ["airline", "origin", "dest", "aircraft_status"]
NUMBERS = [
    "planned_ground",
    "slack_minutes",
    "planned_duration",
    "hour_utc",
    "day_of_week",
    "known_delay",
    "airport_delay",
]

def prepare(flights, levels):
    """Keep the inputs of the model, with the same categories every time."""
    inputs = flights[CATEGORIES + NUMBERS].copy()
    for column in CATEGORIES:
        inputs[column] = inputs[column].astype("category").cat.set_categories(levels[column])
    return inputs

def train(objective, inputs, target, check_inputs, check_target):
    """Add trees one by one, and stop when the validation score stops improving."""
    return lgb.train(
        {"objective": objective, "learning_rate": 0.1, "num_leaves": 63, "verbose": -1, "seed": 7},
        lgb.Dataset(inputs, target),
        num_boost_round=500,
        valid_sets=[lgb.Dataset(check_inputs, check_target)],
        callbacks=[lgb.early_stopping(30), lgb.log_evaluation(50)],
)

if __name__ == "__main__":
    past, check = load("train"), load("validation")
    levels = {column: sorted(past[column].unique()) for column in CATEGORIES}
    x, x_check = prepare(past, levels), prepare(check, levels)
    y, y_check = past["real_delay"], check["real_delay"]
    delay_model = train("regression_l1", x, y, x_check, y_check)
    risk_model = train("binary", x, y >= LATE, x_check, y_check >= LATE)
    FOLDER.mkdir(parents=True, exist_ok=True)
    delay_model.save_model(FOLDER / "delay.txt")
    risk_model.save_model(FOLDER / "risk.txt")
    prediction = delay_model.predict(x_check).clip(min=0)
    print("Simple rule:", score(y_check, simple_rule(check)))
    print("Model: ", score(y_check, prediction, risk_model.predict(x_check)))
    gains = zip(risk_model.feature_importance("gain"), risk_model.feature_name())
    print("Most useful:", [name for _, name in sorted(gains, reverse=True)[:5]])