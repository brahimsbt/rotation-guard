import numpy as np

from rotation_guard.model import final


def test_alert_quality():
    late = np.array([True, True, True, False])
    alert = np.array([True, True, False, False])
    assert final.alert_quality(late, alert) == {"precision": 1.0, "recall": 0.667}

def test_calibration_of_an_honest_model():
    risk = np.array([0.25] * 4 + [0.75] * 4)
    late = np.array([True, False, False, False, True, True, True, False])
    assert final.calibration(late, risk) == [(0.25, 0.25), (0.75, 0.75)]