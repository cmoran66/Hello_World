# DATASCI 204: Data Engineering

Course workspace for UC Berkeley DATASCI 204: notes, labs, assignments and study materials.

## Layout

```
assignments/     one folder per graded assignment
labs/            in-class and async hands-on work, one folder per week
notes/           weekly notes (copy notes/_template.md)
study/           study-guide.md: topic review with practice questions and answers
practice/
  sql/           SQLite practice database + 9 exercises (joins, NULLs, windows, modeling)
  etl/           small tested, idempotent ETL pipeline to read and extend
docker-compose.yml   local Postgres 16 for SQL work
requirements.txt     Python dependencies
```

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Optional, for Postgres:

```bash
docker compose up -d
psql postgresql://student:student@localhost:5432/ds204
```

## Start studying

```bash
python practice/sql/setup_db.py
python practice/sql/run_query.py "SELECT * FROM customers"
```

Then work through `practice/sql/exercises.md` and `study/study-guide.md`.

```bash
python -m pytest practice/etl
```

## Academic integrity

Check the syllabus for what's allowed on graded work, including AI tools, and keep graded submissions your own.
