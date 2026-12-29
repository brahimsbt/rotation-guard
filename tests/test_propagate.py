from rotation_guard.simulate.propagate import Leg, build_routes, propagate


def leg(name, origin, dest, departure, arrival, linked=True, tail="N1", previous_arr=None):
    """A flight with a minimum stop of 30 minutes."""
    return Leg(
        name, tail, origin, dest, departure, arrival, departure, arrival, previous_arr, 30, linked
    )

FIRST = leg("first", "LAS", "DEN", 100, 200)
SECOND = leg("second", "DEN", "MDW", 250, 350)

def test_delay_shrinks_at_each_stop():
    # Lands at 110, ready at 140: 40 minutes late. The next stop recovers 20 minutes.
    assert propagate(110, [FIRST, SECOND]) == [40, 20]

def test_early_aircraft_waits_for_its_schedule():
    assert propagate(0, [FIRST, SECOND]) == [0, 0]

def test_route_stops_when_the_chain_is_broken():
    broken = leg("third", "PHX", "LAX", 500, 600, linked=False)
    routes = build_routes([FIRST._replace(linked=False), SECOND, broken])
    assert [x.flight_id for x in routes["first"]] == ["first", "second"]
    assert [x.flight_id for x in routes["third"]] == ["third"]