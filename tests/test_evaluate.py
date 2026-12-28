import pandas as pd

from rotation_guard.model import evaluate


def test_periods_do_not_overlap():
    train, validation, test = evaluate.PERIODS.values()
    assert train[1] < validation[0]
    assert validation[1] < test[0]

def test_simple_rule_never_predicts_a_negative_delay():
    flights = pd.DataFrame({"known_delay": [87, 5, -10], "slack_minutes": [8, 20, 0]})
    assert evaluate.simple_rule(flights).tolist() == [79, 0, 0]

def test_perfect_prediction_has_no_error():
    real = pd.Series([0, 40, 5])
    assert evaluate.score(real, real) == {"error_minutes": 0.0, "pr_auc": 1.0}