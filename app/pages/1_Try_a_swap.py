"""Choose two flights and see what happens if they exchange their aircraft."""

import streamlit as st
from demo_days import choose_day, recommended

st.set_page_config(page_title="Try a swap", layout="wide")

st.title("Try your own swap")
st.write(
 "Two aircraft at the same airport exchange their next flights, until the end of the day. "
 "The page opens on the best swap of the day. Change a flight to try your own."
)

day = choose_day()
flights = day["flights"]
order = sorted(flights, key=lambda flight: (flights[flight]["origin"], flights[flight]["name"]))
best = recommended(day)[0]["flights"]

def pick(column, label, flight):
    """Show one list of flights, grouped by airport."""
    return column.selectbox(
    label,
    order,
    index=order.index(flight),
    format_func=lambda x: flights[x]["name"],
    key=f"{label} {day['day']}",
)

left, right = st.columns(2)
a = pick(left, "Flight A", best[0])
b = pick(right, "Flight B", best[1])

if a == b:
    st.error("Choose two different flights.")
    st.stop()
if flights[a]["origin"] != flights[b]["origin"]:
    st.error(
    f"This swap is impossible. The two aircraft are not at the same airport: "
    f"one is in {flights[a]['origin']}, the other in {flights[b]['origin']}."
    )
    st.stop()


swap = next(swap for swap in day["swaps"] if set(swap["flights"]) == {a, b})
after = dict(zip(swap["flights"], swap["delays"]))

if swap["expected"] >= 15:
    st.success(
        f"Expected gain: {swap['expected']} minutes in total. One of the flights may leave later."
    )
elif swap["expected"] > 0:
    st.info(f"Small gain: {swap['expected']} minutes. It is probably not worth the work.")
else:
    st.warning(f"Keep the planned aircraft. Expected gain: {swap['expected']} minutes.")

left, right = st.columns(2)
for column, flight, other in ((left, a, b), (right, b, a)):
    info = flights[flight]
    column.subheader(info["name"])
    column.write(
        f"Planned aircraft: {info['aircraft']}. With the swap: {flights[other]['aircraft']}."
    )
    column.dataframe(
        [
            {"Flight": leg, "Delay without swap (min)": before, "Delay with swap (min)": new}
                for leg, before, new in zip(info["route"], info["delays"], after[flight])
        ],
        hide_index=True,
    )
st.caption(
    f"With the real arrival times, this swap changes the total delay by {-swap['replayed']:+} "
    f"minutes in the simulator. {day['warning']}"
)