from test_propagate import FIRST, leg

from rotation_guard.simulate.swaps import Swap, explain, swap_gain

LATER = leg("later", "LAS", "PHX", 160, 220, tail="N2")

def test_good_swap_saves_time():
    # N1 lands at 120 and N2 at 60. N2 is ready for the first flight, N1 for the later one.
    assert swap_gain([FIRST], [LATER], 120, 60) == 50

def test_two_early_aircraft_gain_nothing():
    assert swap_gain([FIRST], [LATER], 50, 60) == 0

def test_reason_names_the_late_aircraft_first():
    routes = {"first": [FIRST], "later": [LATER]}
    text = explain(Swap("first", "later", 50), routes, {"first": 120, "later": 60})
    assert text.startswith("N1 should leave LAS for DEN 50 min late. N2 can take this flight.")