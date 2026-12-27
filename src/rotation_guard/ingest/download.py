"""Download monthly flight files from the US Bureau of Transportation Statistics."""

import time
import zipfile
from pathlib import Path

import requests

BASE_URL = "https://transtats.bts.gov/PREZIP/"
PREFIX = "On_Time_Reporting_Carrier_On_Time_Performance_1987_present"
RAW_DIR = Path("data/raw")

def list_months():
    """Return the 12 months of the project, from November 2025 to October 2026."""
    return [(2025, 11), (2025, 12)] + [(2026, month) for month in range(1, 11)]

def file_name(year, month):
    return f"{PREFIX}_{year}_{month}.zip"

def download_month(year, month, folder=RAW_DIR, attempts=3):
    """Download one month, unless the file is already there."""
    target = folder / file_name(year, month)
    if target.exists():
        return target
    folder.mkdir(parents=True, exist_ok=True)
    part = target.with_suffix(".part")
    for attempt in range(1, attempts + 1):
        try:
            with requests.get(BASE_URL + target.name, stream=True, timeout=60) as response:
                response.raise_for_status()
                with part.open("wb") as file:
                    for chunk in response.iter_content(1_000_000):
                        file.write(chunk)
            if not zipfile.is_zipfile(part):
                raise requests.RequestException("The file is not a valid zip")
            part.replace(target)
            return target
        except requests.RequestException:
            if attempt == attempts:
                raise
            time.sleep(5 * attempt)

if __name__ == "__main__":
    for year, month in list_months():
        path = download_month(year, month)
        print(f"{year}-{month:02d}: {path.stat().st_size / 1e6:.0f} MB")