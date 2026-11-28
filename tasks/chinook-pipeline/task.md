# Task: Chinook sales analytics

Get sales out of the `chinook` PostgreSQL database into a Parquet file, answer four business questions with DuckDB SQL, and run everything from one Python script.

```
chinook_task/
  .env                       PGHOST, PGPORT, PGDATABASE, PGUSER, PGPASSWORD
  main.py                    runs step 1, then step 2
  extract.sql                step 1: PostgreSQL query
  sales.parquet              written by main.py in step 1
  analytics/                 step 2: DuckDB queries, each reading sales.parquet
    monthly_revenue.sql
    support_agents.sql
    top_artists.sql
    countries.sql
  results/                   written by main.py in step 2, one file per query
    monthly_revenue.csv
    support_agents.csv
    top_artists.csv
    countries.csv
```

**Filters.** At the top of `main.py`, as variables, never written in the SQL:
```python
START = date(2024, 1, 1)     # invoice_date >= START
END = date(2025, 1, 1)       # invoice_date < END
COUNTRIES = None             # None = all countries, or a list such as ["USA", "Canada"]
```

**1. Extract.** `extract.sql` joins `invoice_line`, `invoice`, `customer`, `employee` (the customer's support agent), `track`, `album`, `artist` and `genre` into one row per invoice line. It filters with `%(start)s`, `%(end)s` and `%(countries)s`. Keep the invoice, its date, the customer (id, name, country), the support agent, the track, artist and genre, the unit price, the quantity, and `revenue = unit_price × quantity`. `main.py` runs it with psycopg (credentials from `.env`) and saves the result as **`sales.parquet`**.

**2. Analytics.** Each request below is one DuckDB query in `analytics/`. `main.py` runs it on `sales.parquet` and saves the answer as the `.csv` of the same name in `results/`.

- **`monthly_revenue`:** "How much did we earn each month, from how many invoices, and how did each month change compared with the month before, in %?"
- **`support_agents`:** "For each support agent: how many customers bought something, and how much revenue did they bring? Best agent first."
- **`top_artists`:** "Which are the 3 best-earning artists in each genre? If artists earn exactly the same, don't drop any of them."
- **`countries`:** "How much revenue does each country bring, and what share of the total is that, in %? Biggest first."

**Check.** The total revenue in `sales.parquet` must equal PostgreSQL's `sum(total)` from `invoice` for the same filters:

- **2024, all countries:** 447 rows and 477.53 revenue. The four answers have 12, 3, 69 and 20 rows.
- **2024, USA and Canada:** 145 rows and 170.55 revenue.
