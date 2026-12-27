import requests

from rotation_guard.ingest import download


def test_twelve_months_from_november_to_october():
    months = download.list_months()
    assert len(months) == 12
    assert months[0] == (2025, 11)
    assert months[-1] == (2026, 10)

def test_file_name_has_no_zero_before_the_month():
    assert download.file_name(2026, 3).endswith("_2026_3.zip")

def test_existing_file_is_not_downloaded_again(tmp_path, monkeypatch):
    existing = tmp_path / download.file_name(2026, 3)
    existing.write_text("already here")

    def no_network(*args, **kwargs):
        raise AssertionError("The network should not be used")
    
    monkeypatch.setattr(requests, "get", no_network)
    assert download.download_month(2026, 3, folder=tmp_path) == existing
