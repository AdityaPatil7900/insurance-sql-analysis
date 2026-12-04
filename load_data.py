"""Load insurance.csv into a SQLite database (insurance.db).

Reads the 1,338-row insurance dataset (reused from the Insurance Cost
Predictor project) and writes it to the `insurance` table, plus a small
`region_lookup` table used by the JOIN query in queries.sql.

Usage:
    python load_data.py
"""
import sqlite3

import pandas as pd

CSV_PATH = "insurance.csv"
DB_PATH = "insurance.db"

# region_lookup is the honest second table for the JOIN query:
# the source data has only one table, so the lookup maps the short
# region codes to their full names instead of faking a join.
REGION_LOOKUP = [
    ("northeast", "Northeast"),
    ("northwest", "Northwest"),
    ("southeast", "Southeast"),
    ("southwest", "Southwest"),
]


def main() -> None:
    df = pd.read_csv(CSV_PATH)
    print(f"Loaded {len(df):,} rows, columns: {list(df.columns)}")

    conn = sqlite3.connect(DB_PATH)
    try:
        df.to_sql("insurance", conn, if_exists="replace", index=False)
        lookup = pd.DataFrame(
            REGION_LOOKUP, columns=["region", "region_full_name"]
        )
        lookup.to_sql("region_lookup", conn, if_exists="replace", index=False)
        n_ins = conn.execute("SELECT COUNT(*) FROM insurance").fetchone()[0]
        n_lkp = conn.execute("SELECT COUNT(*) FROM region_lookup").fetchone()[0]
        print(f"Wrote {n_ins:,} rows to table 'insurance'")
        print(f"Wrote {n_lkp} rows to table 'region_lookup'")
    finally:
        conn.close()
    print(f"Database ready: {DB_PATH}")


if __name__ == "__main__":
    main()
