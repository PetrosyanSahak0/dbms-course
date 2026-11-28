from datetime import date
from decimal import Decimal
import os
from pathlib import Path

import duckdb
from dotenv import load_dotenv
import psycopg
from psycopg import ClientCursor
import pyarrow as pa
import pyarrow.parquet as pq

# Filters: change them here, never in the SQL.
START = date(2024, 1, 1)     # invoice_date >= START
END = date(2025, 1, 1)       # invoice_date < END
COUNTRIES = None             # None = all countries, or a list such as ["USA", "Canada"]

BASE_DIR = Path(__file__).resolve().parent
EXTRACT_SQL = BASE_DIR / "queries" / "extract" / "sales.sql"
ANALYTICS_DIR = BASE_DIR / "queries" / "analytics"
RAW_PARQUET = BASE_DIR / "results" / "raw" / "sales.parquet"
RESULTS_ANALYTICS_DIR = BASE_DIR / "results" / "analytics"


def extract():
    load_dotenv(BASE_DIR / ".env")
    RAW_PARQUET.parent.mkdir(parents=True, exist_ok=True)

    params = {
        "start": START,
        "end": END,
        "countries": COUNTRIES,
    }

    sql = EXTRACT_SQL.read_text(encoding="utf-8")

    with psycopg.connect(
        host=os.environ["PGHOST"],
        port=os.environ.get("PGPORT", "5432"),
        dbname=os.environ["PGDATABASE"],
        user=os.environ["PGUSER"],
        password=os.environ["PGPASSWORD"],
    ) as conn:
        with ClientCursor(conn) as cur:
            cur.execute(sql, params)
            columns = [desc.name for desc in cur.description]
            rows = cur.fetchall()

        col_data = {}
        for idx, col_name in enumerate(columns):
            col_data[col_name] = [
                float(row[idx]) if isinstance(row[idx], Decimal) else row[idx]
                for row in rows
            ]

        table = pa.table(col_data)
        pq.write_table(table, RAW_PARQUET)
        print(f"[Step 1] Extracted {table.num_rows} rows -> {RAW_PARQUET}")

        # Verify Parquet revenue matches PostgreSQL invoice.total
        check_sql = """
            SELECT COALESCE(SUM(i.total), 0)::NUMERIC(12, 2)
            FROM invoice i
            JOIN customer c ON i.customer_id = c.customer_id
            WHERE i.invoice_date >= %(start)s
              AND i.invoice_date < %(end)s
              AND (%(countries)s::TEXT[] IS NULL OR c.country = ANY(%(countries)s::TEXT[]))
        """
        with ClientCursor(conn) as cur:
            cur.execute(check_sql, params)
            pg_total = Decimal(str(cur.fetchall()[0][0]))

    duck_res = duckdb.sql(
        f"SELECT COALESCE(ROUND(SUM(revenue), 2), 0) FROM '{RAW_PARQUET.as_posix()}'"
    ).fetchall()[0][0]
    parquet_total = Decimal(f"{duck_res:.2f}")

    assert pg_total == parquet_total, (
        f"Revenue mismatch! PostgreSQL invoice.total={pg_total}, "
        f"Parquet SUM(revenue)={parquet_total}"
    )
    print(f"[Check] Verified total revenue matches PostgreSQL: ${parquet_total:,.2f}")


def analytics():
    RESULTS_ANALYTICS_DIR.mkdir(parents=True, exist_ok=True)
    os.chdir(BASE_DIR)

    con = duckdb.connect()
    for sql_file in sorted(ANALYTICS_DIR.glob("*.sql")):
        query = sql_file.read_text(encoding="utf-8").strip()
        out_csv = RESULTS_ANALYTICS_DIR / f"{sql_file.stem}.csv"
        con.sql(query).write_csv(out_csv.as_posix())
        print(f"[Step 2] Wrote {out_csv}")
    con.close()


if __name__ == "__main__":
    extract()
    analytics()
