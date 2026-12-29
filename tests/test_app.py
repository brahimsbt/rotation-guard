from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = Path(__file__).parents[1] / "app"

def open_page(name):
    page = AppTest.from_file(str(APP / name), default_timeout=30).run()
    assert not page.exception
    return page

def test_main_page_opens_on_a_typical_day():
    page = open_page("Swaps_of_the_day.py")
    assert page.selectbox[0].value == "2026-10-14"
    assert page.metric[0].label == "Flights watched"

def test_every_day_opens():
    page = open_page("Swaps_of_the_day.py")
    seen = set()
    for i in range(5):
        page.selectbox[0].select_index(i).run()
        assert not page.exception
        seen.add(page.selectbox[0].value)
    assert len(seen) == 5

def test_swap_between_two_airports_is_refused():
    page = open_page("pages/1_Try_a_swap.py")
    flights = page.selectbox[1].options
    other = next(i for i, name in enumerate(flights) if name[-7:-4] != flights[0][-7:-4])
    page.selectbox[1].select_index(0)
    page.selectbox[2].select_index(other).run()
    assert "not at the same airport" in page.error[0].value