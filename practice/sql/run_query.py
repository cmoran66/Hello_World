"""Run a SQL query against shop.db and print the result as a table.

Usage:
    python practice/sql/run_query.py "SELECT * FROM customers"
    python practice/sql/run_query.py my_answer.sql
"""

import sqlite3
import sys
from pathlib import Path

DB_PATH = Path(__file__).with_name("shop.db")


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    arg = sys.argv[1]
    sql = Path(arg).read_text() if arg.endswith(".sql") else arg
    if not DB_PATH.exists():
        sys.exit("shop.db not found; run: python practice/sql/setup_db.py")

    con = sqlite3.connect(DB_PATH)
    cur = con.execute(sql)
    headers = [d[0] for d in cur.description or []]
    rows = cur.fetchall()
    con.close()

    widths = [max(len(str(x)) for x in [h, *(r[i] for r in rows)]) for i, h in enumerate(headers)]
    print(" | ".join(h.ljust(w) for h, w in zip(headers, widths)))
    print("-+-".join("-" * w for w in widths))
    for r in rows:
        print(" | ".join(str(v).ljust(w) for v, w in zip(r, widths)))
    print(f"({len(rows)} rows)")


if __name__ == "__main__":
    main()
