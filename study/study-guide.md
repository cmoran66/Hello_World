# Data Engineering Study Guide

Core topics in a graduate data engineering course. Match these against your syllabus and drop or reorder sections to fit. Each section ends with practice questions; answers are folded so you can try first.

---

## 1. What data engineering is

Data engineers build and run the systems that move data from where it is produced to where it is used, reliably and at scale.

- **Data lifecycle:** generate → ingest → store → transform → serve (analytics, ML, applications).
- **Undercurrents** that cut across every stage: security, data management and governance, DataOps, orchestration, architecture.
- **OLTP vs. OLAP:** OLTP systems handle many small reads/writes (orders, logins); OLAP systems scan large volumes for analysis (dashboards, reports).

**Practice**
1. Name the lifecycle stage for each: a Kafka topic receiving clickstream events; a nightly dbt job; a Tableau dashboard.
2. Why would you not run heavy analytical queries directly on a production OLTP database?

<details><summary>Answers</summary>

1. Ingestion; transformation; serving.
2. Big scans compete for CPU, memory and locks with the transactions the application needs, slowing or blocking users. Row-oriented OLTP storage is also inefficient for scanning a few columns over many rows. Replicate to a warehouse or read replica instead.
</details>

---

## 2. Linux, the command line and Git

- Navigation and files: `pwd`, `ls -la`, `cd`, `mkdir -p`, `cp`, `mv`, `rm`.
- Inspecting data: `head`, `tail`, `wc -l`, `cut -d, -f2`, `sort | uniq -c`, `grep`, `less`.
- Pipes `|` and redirection `>`, `>>`, `2>&1`.
- Permissions: `chmod +x script.sh`; `rwx` for owner/group/other.
- Git: `status`, `add`, `commit`, `branch`, `switch`, `merge`, `pull`, `push`; resolve conflicts by editing and committing.

**Practice**
1. Count distinct values in column 3 of `events.csv`, skipping the header.
2. What's the difference between `git fetch` and `git pull`?

<details><summary>Answers</summary>

1. `tail -n +2 events.csv | cut -d, -f3 | sort | uniq | wc -l` (breaks on quoted commas; use `csvkit` or Python for real CSVs).
2. `fetch` downloads remote commits without changing your branch; `pull` is fetch plus merge (or rebase) into your current branch.
</details>

---

## 3. Containers (Docker)

- **Image:** read-only template built from a `Dockerfile`. **Container:** a running instance of an image.
- Containers are isolated processes sharing the host kernel, lighter than VMs.
- `docker run -p 5432:5432 -e VAR=x image`, `docker ps`, `docker logs`, `docker exec -it <c> bash`.
- **Volumes** persist data beyond a container's life. **Docker Compose** defines multi-container setups in YAML (see `docker-compose.yml` in this repo).
- Layer caching: put rarely changing steps (installing dependencies) before frequently changing ones (copying your code).

**Practice**
1. You restart a Postgres container and your tables are gone. Why, and how do you fix it?
2. Why copy `requirements.txt` and run `pip install` *before* `COPY . .` in a Dockerfile?

<details><summary>Answers</summary>

1. Data was written to the container's writable layer, which is discarded with the container. Mount a named volume at `/var/lib/postgresql/data`.
2. So the dependency layer stays cached when only code changes; rebuilds are much faster.
</details>

---

## 4. Relational databases and SQL

- Tables, rows, columns; **primary keys** identify rows; **foreign keys** reference other tables.
- Core SQL: `SELECT … FROM … WHERE … GROUP BY … HAVING … ORDER BY … LIMIT`.
- Logical order of evaluation: `FROM/JOIN → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT`. This is why you can't use a `SELECT` alias in `WHERE`.
- Joins: `INNER`, `LEFT`, `RIGHT`, `FULL OUTER`, `CROSS`. Watch for row multiplication with one-to-many joins.
- `NULL` is unknown: `NULL = NULL` is not true; use `IS NULL`. `COUNT(*)` counts rows, `COUNT(col)` skips NULLs.
- **CTEs** (`WITH x AS (...)`) and **window functions** (`ROW_NUMBER() OVER (PARTITION BY … ORDER BY …)`, running totals with `SUM() OVER`).
- **Indexes** (usually B-trees) speed lookups and joins but slow writes and use space. `EXPLAIN` shows the query plan.
- **Transactions and ACID:** Atomicity, Consistency, Isolation, Durability.

Hands-on: `practice/sql/` has a runnable database and exercises.

**Practice**
1. `WHERE` vs. `HAVING`?
2. A `LEFT JOIN` from customers to orders, then `WHERE orders.amount > 100`. What happens to customers with no orders?
3. Get each customer's most recent order.

<details><summary>Answers</summary>

1. `WHERE` filters rows before grouping; `HAVING` filters groups after aggregation.
2. They're dropped: their `amount` is NULL, and `NULL > 100` isn't true, so it effectively becomes an inner join. Put the condition in the `ON` clause to keep them.
3. ```sql
   WITH ranked AS (
     SELECT o.*, ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_date DESC) AS rn
     FROM orders o
   )
   SELECT * FROM ranked WHERE rn = 1;
   ```
</details>

---

## 5. Data modeling

- **Normalization** reduces redundancy and update anomalies:
  - **1NF:** atomic values, no repeating groups.
  - **2NF:** 1NF + no partial dependency on part of a composite key.
  - **3NF:** 2NF + no transitive dependency (non-key → non-key).
- **ER diagrams:** entities, attributes, relationships and cardinality (1:1, 1:N, M:N; M:N needs a junction table).
- **Dimensional modeling (Kimball):** a **fact table** of measurements (sales amount, quantity) at a declared **grain**, joined to **dimension tables** of context (date, product, store).
  - **Star schema:** denormalized dimensions. **Snowflake:** normalized dimensions.
- **Slowly changing dimensions:** Type 1 overwrite; Type 2 add a new row with effective dates and a current flag; Type 3 add a "previous value" column.
- Normalize for OLTP write integrity; denormalize for OLAP read speed.

**Practice**
1. Table `enrollment(student_id, course_id, student_name, course_title, grade)` with key `(student_id, course_id)`. Which normal form does it violate, and how do you fix it?
2. A customer moves from Oakland to Berkeley. Which SCD type keeps both addresses so last year's sales still roll up to Oakland?
3. What is the "grain" of a fact table, and why decide it first?

<details><summary>Answers</summary>

1. 2NF: `student_name` depends only on `student_id`, `course_title` only on `course_id`. Split into `students`, `courses` and `enrollment(student_id, course_id, grade)`.
2. Type 2.
3. What one row represents (e.g. one line item on one receipt). Every fact and dimension must be consistent with it; mixing grains produces double counting.
</details>

---

## 6. NoSQL and choosing a store

| Type | Examples | Good for |
|---|---|---|
| Key-value | Redis, DynamoDB | caching, sessions, very fast lookups by key |
| Document | MongoDB | nested, flexible-schema JSON records |
| Wide-column | Cassandra, Bigtable | huge write volumes, time series by partition key |
| Graph | Neo4j | relationships: social networks, recommendations, fraud |
| Columnar warehouse | BigQuery, Snowflake, Redshift | analytical scans and aggregates |

- **CAP theorem:** during a network **P**artition, a distributed system must choose **C**onsistency or **A**vailability.
- **ACID vs. BASE** (Basically Available, Soft state, Eventually consistent).
- Schema-on-write (relational) vs. schema-on-read (data lakes, many NoSQL stores).

**Practice**
1. Pick a store: (a) a shopping cart that must load in milliseconds; (b) "friends of friends who like jazz"; (c) product catalog items with very different attributes per category.
2. Explain the CAP trade-off in one sentence for a system that chooses availability.

<details><summary>Answers</summary>

1. (a) Key-value (Redis); (b) graph (Neo4j); (c) document (MongoDB).
2. When nodes can't talk to each other, it keeps answering requests, accepting that some answers may be stale until the partition heals.
</details>

---

## 7. File formats and storage

- **Row formats:** CSV, JSON/JSON Lines, Avro (binary, schema included, good for streaming and schema evolution).
- **Columnar formats:** Parquet, ORC. They read only the needed columns, compress well and store min/max statistics for skipping.
- **Partitioning:** lay files out by a column (e.g. `dt=2026-12-01/`) so queries can prune whole folders.
- **Object storage** (S3, GCS, Azure Blob) as the base of data lakes; **lakehouse table formats** (Delta Lake, Apache Iceberg, Hudi) add ACID transactions, schema evolution and time travel on top of Parquet.

**Practice**
1. Why does `SELECT AVG(price) FROM sales` read far less data from Parquet than from CSV?
2. Risk of partitioning by `user_id` with millions of users?

<details><summary>Answers</summary>

1. Parquet stores each column separately and compressed, so only the `price` column is read; CSV requires reading every byte of every row.
2. Millions of tiny files and directories ("small files problem"): slow listing, metadata overhead, poor compression. Partition by low-to-moderate cardinality columns like date.
</details>

---

## 8. Pipelines: batch, ETL/ELT and orchestration

- **ETL:** transform before loading. **ELT:** load raw into the warehouse, transform there (dbt is the common tool).
- **Idempotency:** rerunning a job for the same input yields the same result. Use overwrite-by-partition or `MERGE`/upsert, not blind appends.
- **Backfills:** rerun a pipeline over historical dates; only safe if jobs are idempotent.
- **Orchestration** (Airflow, Dagster, Prefect): pipelines as a **DAG** of tasks with dependencies, schedules, retries and alerts.
- **Data quality:** check row counts, nulls, uniqueness, ranges and referential integrity (Great Expectations, dbt tests).
- **CDC (change data capture):** stream inserts/updates/deletes from a database's log (e.g. Debezium).

Hands-on: `practice/etl/` is a small, tested, idempotent ETL pipeline.

**Practice**
1. A daily job appends yesterday's orders. It fails halfway and Airflow retries it. What goes wrong, and how do you fix it?
2. Why is a DAG *acyclic*?

<details><summary>Answers</summary>

1. Rows loaded before the failure are inserted twice. Make it idempotent: delete-then-insert that day's partition inside a transaction, or upsert on the order key.
2. A cycle means a task would depend on itself, so there's no valid order to run tasks in.
</details>

---

## 9. Distributed processing (Spark)

- **Why distribute:** data too big or too slow for one machine. Split it into **partitions** processed in parallel.
- **MapReduce** idea: map → shuffle (group by key across the network) → reduce.
- **Spark:** a driver plans work; executors run tasks on partitions. DataFrames/Spark SQL are optimized by the Catalyst optimizer.
- **Transformations are lazy** (`select`, `filter`, `groupBy`); **actions** (`count`, `collect`, `write`) trigger execution.
- **Narrow** transformations (filter, map) need no data movement; **wide** ones (groupBy, join) cause a **shuffle**, the most expensive step.
- **Skew:** one key has far more rows than others, so one task runs much longer. Fixes: salting keys, broadcast joins for small tables.

**Practice**
1. You chain five `filter`s and a `select` in Spark and nothing happens. Why?
2. Joining a 2 TB fact table to a 10 MB dimension table: what join strategy should you use?

<details><summary>Answers</summary>

1. They're lazy transformations; nothing runs until an action like `count()` or `write`.
2. Broadcast join: send the small table to every executor so the big table doesn't need to be shuffled.
</details>

---

## 10. Streaming (Kafka)

- **Kafka:** a distributed, append-only log. **Producers** write to **topics**; topics are split into **partitions**; **consumers** in a **consumer group** share partitions and track **offsets**.
- Ordering is guaranteed only within a partition, so key messages (e.g. by `user_id`) to keep related events in order.
- **Delivery semantics:** at-most-once, at-least-once (most common; consumers must handle duplicates), exactly-once (needs idempotent producers and transactions).
- **Event time vs. processing time**; **windows** (tumbling, sliding, session); **watermarks** for late data.
- **Lambda architecture** (separate batch + speed layers) vs. **Kappa** (stream only, replay the log to reprocess).

**Practice**
1. A topic has 4 partitions and your consumer group has 6 consumers. What happens?
2. With at-least-once delivery, how do you avoid double-counting payments downstream?

<details><summary>Answers</summary>

1. Each partition goes to at most one consumer in a group, so 2 consumers sit idle.
2. Make processing idempotent: dedupe on a unique event/payment ID, e.g. upsert keyed on that ID.
</details>

---

## 11. Cloud and operations

- Managed services trade control for less operations work: storage (S3/GCS), warehouses (BigQuery, Snowflake, Redshift), compute (EMR, Dataproc, Databricks), orchestration (MWAA, Cloud Composer).
- **Separation of storage and compute** lets each scale and be billed independently.
- **Cost levers:** partition and cluster tables, select only needed columns, autoscale and shut down idle clusters, lifecycle rules to move cold data to cheaper storage.
- **Security:** least-privilege IAM roles, encryption at rest and in transit, secrets in a secrets manager (never in Git), handling PII.
- **Observability:** logs, metrics, alerts, data lineage, SLAs on freshness.

**Practice**
1. BigQuery bills by bytes scanned. Name two ways to make a query cheaper.
2. Where should a database password for a pipeline live?

<details><summary>Answers</summary>

1. Select only needed columns (no `SELECT *`); filter on the partition column; cluster on common filter columns; query a pre-aggregated table.
2. In a secrets manager or the orchestrator's connection store, injected at runtime; never committed to the repo.
</details>

---

## Quick review: terms

ACID · BASE · CAP · OLTP/OLAP · ETL/ELT · idempotency · backfill · DAG · grain · fact/dimension · star/snowflake · SCD Type 1/2/3 · 1NF/2NF/3NF · partition pruning · columnar storage · Parquet/Avro · lakehouse · shuffle · skew · broadcast join · lazy evaluation · topic/partition/offset · consumer group · at-least-once · watermark · CDC
