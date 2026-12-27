"""Convert the monthly zip files to Parquet, a compact format for analysis."""

import zipfile
from pathlib import Path

import duckdb

from rotation_guard.ingest.download import RAW_DIR, file_name, list_months

PARQUET_DIR = Path("data/parquet")

def convert_month(year, month):
    target = PARQUET_DIR / f"flights_{year}_{month:02d}.parquet"
    if target.exists():
        return target
    PARQUET_DIR.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(RAW_DIR / file_name(year, month)) as archive:
        csv_name = next(name for name in archive.namelist() if name.endswith(".csv"))
        csv_path = Path(archive.extract(csv_name, RAW_DIR))
    part = target.with_suffix(".part")
    duckdb.sql(f"""
        COPY (
            SELECT * FROM read_csv('{csv_path.as_posix()}', all_varchar=true, null_padding=true)
        ) TO '{part.as_posix()}' (FORMAT parquet)
    """)
    part.replace(target)
    csv_path.unlink()
    return target

if __name__ == "__main__":
    for year, month in list_months():
        path = convert_month(year, month)
        print(f"{year}-{month:02d}: {path.stat().st_size / 1e6:.0f} MB")
    duckdb.sql(f"""
        SELECT Year, CAST(Month AS INTEGER) AS month, COUNT(*) AS flights
        FROM '{PARQUET_DIR.as_posix()}/*.parquet'
        GROUP BY ALL
        ORDER BY ALL
    """).show()
