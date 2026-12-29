"""Read the days prepared for the demo."""

import json
from pathlib import Path

import streamlit as st

FOLDER = Path(__file__).parent / "days"
FIRST = "2026-10-14" # open on a typical day, not on the best one

@st.cache_data
def load_days():
    """Read the five files once, and keep them in memory."""
    return {path.stem: json.loads(path.read_text("utf-8")) for path in FOLDER.glob("*.json")}

def choose_day():
    """Show the list of days and return the content of the selected day."""
    days = load_days()
    order = sorted(days)
    selected = st.selectbox(
        "Day",
        order,
        index=order.index(FIRST),
        format_func=lambda day: f"{day}: {days[day]['label']}",
    )
    return days[selected]

def recommended(day):
    """The swaps chosen by the tool, best first."""
    by_flights = {tuple(swap["flights"]): swap for swap in day["swaps"]}
    return [by_flights[tuple(pair)] for pair in day["chosen"]]

def total(day, column):
    """Add the minutes of the recommended swaps."""
    return sum(swap[column] for swap in recommended(day))