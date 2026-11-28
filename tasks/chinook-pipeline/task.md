# Task: Chinook sales analytics

Get sales out of the `chinook` PostgreSQL database into a Parquet file, answer four business questions with DuckDB SQL, and run everything from one Python script.

```
chinook-pipeline/
  task.md                    this file
  .env                       PGHOST, PGPORT, PGDATABASE, PGUSER, PGPASSWORD
  main.py                    runs step 1, then step 2
  queries/
    extract/
      sales.sql              step 1: PostgreSQL query
    analytics/               step 2: DuckDB queries, each reading results/raw/sales.parquet
      monthly_revenue.sql
      support_agents.sql
      top_artists.sql
      countries.sql
  results/
    raw/
      sales.parquet          written by main.py in step 1
    analytics/               written by main.py in step 2, one file per query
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

**1. Extract.** `queries/extract/sales.sql` joins `invoice_line`, `invoice`, `customer`, `employee` (the customer's support agent), `track`, `album`, `artist` and `genre` into one row per invoice line. It filters with the placeholders `%(start)s`, `%(end)s` and `%(countries)s`. Keep the invoice, its date, the customer (id, name, country), the support agent, the track, artist and genre, the unit price, the quantity, and `revenue = unit_price × quantity`. `main.py` runs it with psycopg (credentials from `.env`), passing `START`, `END` and `COUNTRIES` as **query parameters**: never put the values into the SQL as a string (no f-strings, no `+`, no `%` formatting). It saves the result as **`results/raw/sales.parquet`**.

**2. Analytics.** Each request below is one DuckDB query in `queries/analytics/`. `main.py` runs it on `results/raw/sales.parquet` and saves the answer as the `.csv` of the same name in `results/analytics/`.

- **`monthly_revenue`:** "How much did we earn each month, from how many invoices, and how did each month change compared with the month before, in %?"
- **`support_agents`:** "For each support agent: how many customers bought something, and how much revenue did they bring? Best agent first."
- **`top_artists`:** "Which are the 3 best-earning artists in each genre? If artists earn exactly the same, don't drop any of them."
- **`countries`:** "How much revenue does each country bring, and what share of the total is that, in %? Biggest first."

**Check.** The total revenue in `results/raw/sales.parquet` must equal PostgreSQL's `sum(total)` from `invoice` for the same filters:
