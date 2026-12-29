from rotation_guard.simulate.choose import choose
from rotation_guard.simulate.swaps import Swap


def test_best_first_is_not_always_the_best():
    # Taking A-B first blocks the two others: 50 minutes instead of 85.
    swaps = [Swap("A", "B", 50), Swap("A", "C", 45), Swap("B", "D", 40)]
    assert sum(swap.gain for swap in choose(swaps)) == 85

def test_limit_and_small_gains():
    swaps = [Swap("A", "B", 50), Swap("C", "D", 30), Swap("E", "F", 5)]
    assert choose(swaps, limit=1) == [swaps[0]]
    assert choose(swaps) == swaps[:2]