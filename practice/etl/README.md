# Mini ETL pipeline

A small batch pipeline that loads a day of bike-trip records from CSV into SQLite. It demonstrates extract/transform/load separation, data-quality checks, deduplication and an **idempotent** load (delete-and-replace the day's partition inside one transaction).

```bash
python practice/etl/pipeline.py practice/etl/data/trips_2026-12-01.csv
python -m pytest practice/etl
```

The sample file has deliberate problems (messy whitespace, a missing value, a negative duration, a duplicate row and a non-numeric fare) so you can see the rejects report.

Ideas to extend it:
1. Add a second day's CSV and check that loading it leaves day one untouched.
2. Write rejects to a `rejects` table instead of printing them.
3. Swap SQLite for the Postgres in `docker-compose.yml` using `psycopg`, with `INSERT ... ON CONFLICT` as an upsert.
4. Wrap `extract → transform → load` as three tasks in an Airflow or Prefect DAG.
5. Write the clean output to Parquet partitioned by `trip_date` with `pandas` and `pyarrow`.
