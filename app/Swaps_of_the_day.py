"""Rotation Guard: which aircraft should we swap today?"""

import streamlit as st
from demo_days import choose_day, recommended, total

st.set_page_config(page_title="Rotation Guard", layout="wide")

st.title("Which aircraft should we swap today?")
st.write(
    "A late aircraft delays all its next flights. This tool predicts late departures two hours "
    "before, then finds aircraft swaps that stop the delay. It replays real Southwest days."
)

day = choose_day()
flights, swaps = day["flights"], recommended(day)

left, middle, right = st.columns(3)
left.metric("Flights watched", len(flights))
middle.metric("Minutes the tool expected to save", total(day, "expected"))
right.metric("Minutes saved in the replay", total(day, "replayed"))
st.caption(
    f"Decision at {day['decision_time']}. The replay uses the real arrival times. "
    "Both numbers come from a simulator: nobody really made these swaps. "
    "Over the 61 test days, the average was 309 minutes, against 261 with a simple rule."
)

st.subheader("Recommended swaps")
st.dataframe(
    [
        {
            "Flight A": flights[swap["flights"][0]]["name"],
            "Flight B": flights[swap["flights"][1]]["name"],
            "Expected (min)": swap["expected"],
            "Replay (min)": swap["replayed"],
            "Why": swap["reason"].split(" Expected gain")[0],
        }
        for swap in swaps
    ],
    hide_index=True,
)
st.warning(day["warning"])

st.subheader("Flights most likely to leave late")
riskiest = sorted(flights.values(), key=lambda flight: -flight["risk"])[:10]
st.dataframe(
    [
        {
            "Flight": flight["name"],
            "Aircraft": flight["aircraft"],
            "Local departure": flight["departure"],
            "Risk of leaving 15+ min late": flight["risk"],
            "Flights left today": len(flight["route"]),
        }
        for flight in riskiest
    ],
    hide_index=True,
    column_config={
        "Risk of leaving 15+ min late": st.column_config.ProgressColumn(
            format="percent", min_value=0, max_value=1
        )
    },
)

with st.expander("What this tool does not know"):
    st.markdown(
        "- Seats: Southwest flies aircraft of different sizes.\n"
        "- Crews and night maintenance.\n"
        "- New delays after the decision, such as bad weather.\n"
        "- Swaps that the airline already made: public data shows the aircraft that really flew."
    )