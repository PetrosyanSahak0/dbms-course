from datetime import date

# Filters: change them here, never in the SQL.
START = date(2024, 1, 1)     # invoice_date >= START
END = date(2025, 1, 1)       # invoice_date < END
COUNTRIES = None             # None = all countries, or a list such as ["USA", "Canada"]


def extract():
    # TODO step 1: read .env, run queries/extract/sales.sql in PostgreSQL with psycopg,
    # passing START, END and COUNTRIES as query parameters (a dict for the
    # %(start)s, %(end)s, %(countries)s placeholders), never by building
    # the SQL as a string. Save the result as results/raw/sales.parquet.
    pass


def analytics():
    # TODO step 2: run every queries/analytics/*.sql in DuckDB on results/raw/sales.parquet,
    # save each answer as results/analytics/<same name>.csv
    pass


if __name__ == "__main__":
    extract()
    analytics()
