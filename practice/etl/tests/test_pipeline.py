import sqlite3
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pipeline  # noqa: E402

SAMPLE = Path(__file__).resolve().parents[1] / "data" / "trips_2026-12-01.csv"


def row(**overrides):
    base = {"trip_id": "x", "started_at": "2026-12-01T08:00:00", "station": "Ashby",
            "duration_min": "10", "fare_usd": "3"}
    return {**base, **overrides}


def test_clean_row_normalizes_station_whitespace_and_case():
    assert pipeline.clean_row(row(station="  ashby ")).station == "Ashby"


@pytest.mark.parametrize("bad", [
    {"duration_min": ""},
    {"duration_min": "-3"},
    {"fare_usd": "not_a_number"},
    {"trip_id": " "},
])
def test_clean_row_rejects_bad_values(bad):
    with pytest.raises(ValueError):
        pipeline.clean_row(row(**bad))


def test_transform_on_sample_file():
    trips, rejects = pipeline.transform(pipeline.extract(SAMPLE))
    assert sorted(t.trip_id for t in trips) == ["t1", "t2", "t6"]
    assert len(rejects) == 4  # missing duration, negative duration, duplicate, bad fare


def test_load_is_idempotent(tmp_path):
    db = tmp_path / "w.db"
    pipeline.run(SAMPLE, db)
    pipeline.run(SAMPLE, db)  # rerun, e.g. an orchestrator retry
    con = sqlite3.connect(db)
    count, total = con.execute("SELECT COUNT(*), SUM(fare_usd) FROM trips").fetchone()
    con.close()
    assert count == 3
    assert total == pytest.approx(12.50)
