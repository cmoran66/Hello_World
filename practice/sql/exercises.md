# SQL Exercises

Setup:

```bash
python practice/sql/setup_db.py
python practice/sql/run_query.py "SELECT * FROM orders"
```

Tables: `customers`, `products`, `orders`, `order_items` (see `setup_db.py`). Revenue for a line = `quantity * price`.
Try each one before opening the answer. The expected row count is a quick self-check.

---

### 1. Filtering (warm-up)
List customers in Berkeley, ordered by signup date. *(2 rows)*

<details><summary>Answer</summary>

```sql
SELECT name, signup_date FROM customers
WHERE city = 'Berkeley'
ORDER BY signup_date;
```
</details>

### 2. NULL handling
Which customers have no city? *(1 row)*

<details><summary>Answer</summary>

```sql
SELECT name FROM customers WHERE city IS NULL;
```
`city = NULL` returns nothing, because comparing to NULL is never true.
</details>

### 3. Inner join + aggregate
Total revenue per product category for **shipped** orders, highest first. *(3 rows)*

<details><summary>Answer</summary>

```sql
SELECT p.category, SUM(oi.quantity * p.price) AS revenue
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
JOIN products p     ON p.product_id = oi.product_id
WHERE o.status = 'shipped'
GROUP BY p.category
ORDER BY revenue DESC;
```
Electronics 194.00, Grocery 77.50, Stationery 25.00.
</details>

### 4. LEFT JOIN: finding what's missing
Customers who have never placed an order. *(1 row)*

<details><summary>Answer</summary>

```sql
SELECT c.name
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
WHERE o.order_id IS NULL;
```
Eli. (`NOT EXISTS` works too.)
</details>

### 5. HAVING
Customers with more than one order (any status), with their order count. *(2 rows)*

<details><summary>Answer</summary>

```sql
SELECT c.name, COUNT(*) AS n_orders
FROM customers c
JOIN orders o ON o.customer_id = c.customer_id
GROUP BY c.customer_id, c.name
HAVING COUNT(*) > 1;
```
</details>

### 6. The LEFT JOIN trap
This query is meant to list **every** customer with their number of shipped orders (0 if none). Why does it return only 4 rows, and how do you fix it?

```sql
SELECT c.name, COUNT(o.order_id) AS shipped
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
WHERE o.status = 'shipped'
GROUP BY c.customer_id, c.name;
```

<details><summary>Answer</summary>

The `WHERE` runs after the join and removes rows where `o.status` is NULL (Eli) or not shipped (Ben's only order), turning it into an inner join. Move the filter into the join:

```sql
SELECT c.name, COUNT(o.order_id) AS shipped
FROM customers c
LEFT JOIN orders o
  ON o.customer_id = c.customer_id AND o.status = 'shipped'
GROUP BY c.customer_id, c.name;
```
Now 6 rows, with Ben and Eli at 0.
</details>

### 7. CTE + window function
Each customer's most recent order (id and date). *(5 rows)*

<details><summary>Answer</summary>

```sql
WITH ranked AS (
  SELECT o.*,
         ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_date DESC) AS rn
  FROM orders o
)
SELECT customer_id, order_id, order_date FROM ranked WHERE rn = 1;
```
</details>

### 8. Running total
Revenue per shipped order and a running total ordered by date. *(6 rows)*

<details><summary>Answer</summary>

```sql
WITH order_rev AS (
  SELECT o.order_id, o.order_date, SUM(oi.quantity * p.price) AS revenue
  FROM orders o
  JOIN order_items oi ON oi.order_id = o.order_id
  JOIN products p     ON p.product_id = oi.product_id
  WHERE o.status = 'shipped'
  GROUP BY o.order_id, o.order_date
)
SELECT order_id, order_date, revenue,
       SUM(revenue) OVER (ORDER BY order_date) AS running_total
FROM order_rev
ORDER BY order_date;
```
The final running total is 296.50.
</details>

### 9. Modeling question
Sketch a star schema for analyzing these sales. What is the grain of your fact table, and what are the dimensions?

<details><summary>One possible answer</summary>

- **Fact:** `fact_sales`, grain = one product on one order (one `order_items` row). Measures: `quantity`, `revenue`. Keys: `date_key`, `customer_key`, `product_key`, plus `order_id` as a degenerate dimension.
- **Dimensions:** `dim_date` (day, month, quarter, weekday), `dim_customer` (name, city, signup cohort; Type 2 if you need city history), `dim_product` (name, category, price).
- `status` could be a small `dim_order_status` or kept on the fact.
</details>
