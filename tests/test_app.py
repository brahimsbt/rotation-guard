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