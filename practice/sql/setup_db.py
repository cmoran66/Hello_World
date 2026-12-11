"""Create a small practice database (SQLite, no install needed).

Usage:
    python practice/sql/setup_db.py            # writes practice/sql/shop.db
    sqlite3 practice/sql/shop.db               # or open it from Python

Then work through practice/sql/exercises.md.
"""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("shop.db")

SCHEMA = """
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    name        TEXT NOT NULL,
    city        TEXT,
    signup_date TEXT NOT NULL
);

CREATE TABLE products (
    product_id INTEGER PRIMARY KEY,
    name       TEXT NOT NULL,
    category   TEXT NOT NULL,
    price      REAL NOT NULL
);

CREATE TABLE orders (
    order_id    INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
    order_date  TEXT NOT NULL,
    status      TEXT NOT NULL
);

CREATE TABLE order_items (
    order_id   INTEGER NOT NULL REFERENCES orders(order_id),
    product_id INTEGER NOT NULL REFERENCES products(product_id),
    quantity   INTEGER NOT NULL,
    PRIMARY KEY (order_id, product_id)
);
"""

CUSTOMERS = [
    (1, "Ana", "Berkeley", "2025-01-15"),
    (2, "Ben", "Oakland", "2025-02-03"),
    (3, "Chen", "Berkeley", "2025-03-21"),
    (4, "Dana", "San Francisco", "2025-04-10"),
    (5, "Eli", None, "2025-05-30"),
    (6, "Fatima", "Oakland", "2025-06-12"),
]

PRODUCTS = [
    (1, "Notebook", "Stationery", 4.50),
    (2, "Pen 10-pack", "Stationery", 7.00),
    (3, "USB-C Cable", "Electronics", 12.00),
    (4, "Headphones", "Electronics", 79.00),
    (5, "Coffee Beans", "Grocery", 15.50),
    (6, "Desk Lamp", "Home", 34.00),
]

ORDERS = [
    (101, 1, "2025-06-01", "shipped"),
    (102, 1, "2025-07-15", "shipped"),
    (103, 2, "2025-07-20", "cancelled"),
    (104, 3, "2025-08-02", "shipped"),
    (105, 3, "2025-08-30", "shipped"),
    (106, 3, "2025-09-14", "pending"),
    (107, 4, "2025-09-20", "shipped"),
    (108, 6, "2025-10-05", "shipped"),
]

ORDER_ITEMS = [
    (101, 1, 3), (101, 2, 1),
    (102, 4, 1),
    (103, 5, 2),
    (104, 3, 2), (104, 1, 1),
    (105, 5, 4),
    (106, 6, 1), (106, 2, 2),
    (107, 4, 1), (107, 3, 1),
    (108, 5, 1),
]


def build(db_path: Path = DB_PATH) -> Path:
    con = sqlite3.connect(db_path)
    try:
        con.executescript(SCHEMA)
        con.executemany("INSERT INTO customers VALUES (?, ?, ?, ?)", CUSTOMERS)
        con.executemany("INSERT INTO products VALUES (?, ?, ?, ?)", PRODUCTS)
        con.executemany("INSERT INTO orders VALUES (?, ?, ?, ?)", ORDERS)
        con.executemany("INSERT INTO order_items VALUES (?, ?, ?)", ORDER_ITEMS)
        con.commit()
    finally:
        con.close()
    return db_path


if __name__ == "__main__":
    print(f"Created {build()}")
