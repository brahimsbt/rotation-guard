import pandas as pd
import pytest
from fastapi.testclient import TestClient
from test_swaps import FIRST, LATER

from rotation_guard.api import main

DAY = "2026-07-15"

@pytest.fixture
def client(monkeypatch):
    """An API with two small flights, so the test needs no data file."""
    flights = pd.DataFrame({"flight_id": ["first", "later", "far"], "origin": ["LAS", "LAS", "DEN"]})
    routes = {"first": [FIRST], "later": [LATER]}
    arrivals = {"first": 120, "later": 60}
    monkeypatch.setattr(main, "load_day", lambda day: (flights, routes, arrivals))
    return TestClient(main.app)

def ask(client, flight_a, flight_b):
    return client.post("/swaps", json={"day": DAY, "flight_a": flight_a, "flight_b": flight_b})

def test_good_swap(client):
    answer = ask(client, "first", "later")
    assert answer.status_code == 200
    assert answer.json()["expected_gain"] == 50

def test_impossible_swaps_are_refused_with_a_reason(client):
    assert ask(client, "first", "far").json()["detail"].endswith("same airport.")
    assert ask(client, "first", "first").status_code == 422
    assert ask(client, "first", "unknown").status_code == 422

def test_wrong_date_is_refused(client):
    assert client.get("/days/tomorrow").status_code == 422