import lightgbm as lgb
import pandas as pd

from rotation_guard.model import train


def make_flights(count):
    """Small fake flights: the delay follows the last known delay."""
    flights = pd.DataFrame({name: range(count) for name in train.NUMBERS})
    for name in train.CATEGORIES:
        flights[name] = ["A" if row % 2 else "B" for row in range(count)]
    return flights

def test_unknown_airport_does_not_stop_the_model():
    flights = make_flights(4).assign(origin=["A", "B", "NEW", "A"])
    inputs = train.prepare(flights, {name: ["A", "B"] for name in train.CATEGORIES})
    assert inputs["origin"].isna().sum() == 1

def test_saved_model_gives_the_same_answer(tmp_path):
    flights = make_flights(300)
    inputs = train.prepare(flights, {name: ["A", "B"] for name in train.CATEGORIES})
    target = flights["known_delay"]
    model = train.train("regression_l1", inputs, target, inputs, target)
    model.save_model(tmp_path / "model.txt")
    again = lgb.Booster(model_file=tmp_path / "model.txt")
    assert (again.predict(inputs) == model.predict(inputs)).all()