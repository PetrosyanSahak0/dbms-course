from datetime import date

# Filters: change them here, never in the SQL.
START = date(2024, 1, 1)     # invoice_date >= START
END = date(2025, 1, 1)       # invoice_date < END
COUNTRIES = None             # None = all countries, or a list such as ["USA", "Canada"]


def extract():
    # TODO step 1: read .env, run extract.sql in PostgreSQL with psycopg
    # (START, END, COUNTRIES as query parameters), save the result as sales.parquet
    pass


def analytics():
    # TODO step 2: run every analytics/*.sql in DuckDB on sales.parquet,
    # save each answer as results/<same name>.csv
    pass


if __name__ == "__main__":
    extract()
    analytics()
