"""A small, idempotent batch ETL pipeline: CSV -> clean -> SQLite.

Run it for one day's file:
    python practice/etl/pipeline.py practice/etl/data/trips_2026-12-01.csv

Concepts shown (see study guide section 8):
- Extract / Transform / Load as separate, testable functions
- Data-quality rules that reject bad rows and report them instead of failing silently
- Deduplication on a natural key (trip_id)
- Idempotent load: rerunning the same day replaces that day's rows, never duplicates them
"""

from __future__ import annotations

import csv
import sqlite3
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

DEFAULT_DB = Path(__file__).parent / "output" / "warehouse.db"


@dataclass(frozen=True)
class Trip:
    trip_id: str
    trip_date: str  # YYYY-MM-DD, used as the load partition
    started_at: str
    station: str
    duration_min: int
    fare_usd: float


# ---------- Extract ----------
def extract(path: Path) -> list[dict[str, str]]:
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


# ---------- Transform ----------
def clean_row(row: dict[str, str]) -> Trip:
    """Validate and normalize one raw row. Raises ValueError with a reason if invalid."""
    trip_id = (row.get("trip_id") or "").strip()
    if not trip_id:
        raise ValueError("missing trip_id")

    started = datetime.fromisoformat(row["started_at"].strip())

    station = " ".join((row.get("station") or "").split()).title()
    if not station:
        raise ValueError("missing station")

    raw_duration = (row.get("duration_min") or "").strip()
    if not raw_duration:
        raise ValueError("missing duration_min")
    duration = int(raw_duration)
    if duration <= 0:
        raise ValueError(f"non-positive duration_min: {duration}")

    try:
        fare = round(float(row["fare_usd"]), 2)
    except ValueError:
        raise ValueError(f"bad fare_usd: {row['fare_usd']!r}") from None

    return Trip(trip_id, started.date().isoformat(), started.isoformat(), station, duration, fare)


def transform(rows: list[dict[str, str]]) -> tuple[list[Trip], list[tuple[int, str]]]:
    """Return (clean unique trips, rejected rows as (line_number, reason))."""
    good: dict[str, Trip] = {}
    rejects: list[tuple[int, str]] = []
    for line_no, row in enumerate(rows, start=2):  # line 1 is the header
        try:
            trip = clean_row(row)
        except (ValueError, KeyError) as e:
            rejects.append((line_no, str(e)))
            continue
        if trip.trip_id in good:
            rejects.append((line_no, f"duplicate trip_id {trip.trip_id}"))
            continue
        good[trip.trip_id] = trip
    return list(good.values()), rejects


# ---------- Load ----------
def load(trips: list[Trip], db_path: Path = DEFAULT_DB) -> int:
    """Replace each affected day's partition in one transaction (idempotent)."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(db_path)
    try:
        con.execute(
            """CREATE TABLE IF NOT EXISTS trips (
                   trip_id      TEXT PRIMARY KEY,
                   trip_date    TEXT NOT NULL,
                   started_at   TEXT NOT NULL,
                   station      TEXT NOT NULL,
                   duration_min INTEGER NOT NULL CHECK (duration_min > 0),
                   fare_usd     REAL NOT NULL
               )"""
        )
        with con:  # commits on success, rolls back on any error
            for day in {t.trip_date for t in trips}:
                con.execute("DELETE FROM trips WHERE trip_date = ?", (day,))
            con.executemany(
                "INSERT INTO trips VALUES (?, ?, ?, ?, ?, ?)",
                [(t.trip_id, t.trip_date, t.started_at, t.station, t.duration_min, t.fare_usd) for t in trips],
            )
    finally:
        con.close()
    return len(trips)


def run(csv_path: Path, db_path: Path = DEFAULT_DB) -> tuple[int, list[tuple[int, str]]]:
    trips, rejects = transform(extract(csv_path))
    return load(trips, db_path), rejects


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    loaded, rejects = run(Path(sys.argv[1]))
    print(f"Loaded {loaded} trips into {DEFAULT_DB}")
    for line_no, reason in rejects:
        print(f"  rejected line {line_no}: {reason}")
