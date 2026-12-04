"""Run the SQL queries and chart the headline answers.

Reads insurance.db (built by load_data.py), runs the queries with
pandas.read_sql, prints every result, and saves two charts with
Matplotlib/Seaborn to charts/:
  1. avg_charges_by_smoker.png — average charges, smokers vs non-smokers
  2. avg_charges_by_bmi_band.png — average charges by BMI band

Usage:
    python load_data.py   # first, to build insurance.db
    python analysis.py
"""
import os
import sqlite3

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

DB_PATH = "insurance.db"
CHARTS_DIR = "charts"

sns.set_theme(style="whitegrid")


def run_query(conn, sql):
    """Run one SQL string and return the result as a DataFrame."""
    return pd.read_sql(sql, conn)


def save_bar_chart(df, x, y, title, xlabel, ylabel, filename, order=None):
    """Save a labelled bar chart with dollar-formatted y-axis."""
    plt.figure(figsize=(8, 5))
    ax = sns.barplot(data=df, x=x, y=y, order=order, hue=x, legend=False, palette="Blues_d")
    ax.set_title(title, fontsize=13, weight="bold")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.yaxis.set_major_formatter(
        plt.FuncFormatter(lambda v, _: f"${v:,.0f}")
    )
    for bar in ax.patches:
        height = bar.get_height()
        ax.annotate(
            f"${height:,.0f}",
            (bar.get_x() + bar.get_width() / 2, height),
            ha="center",
            va="bottom",
            fontsize=10,
        )
    plt.tight_layout()
    path = os.path.join(CHARTS_DIR, filename)
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"Saved {path}")


def main():
    os.makedirs(CHARTS_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    try:
        # --- Chart 1: smokers vs non-smokers (Q5 logic) -------------------
        smoker_df = run_query(
            conn,
            """
            SELECT smoker, COUNT(*) AS n, AVG(charges) AS avg_charges
            FROM insurance
            GROUP BY smoker
            ORDER BY avg_charges DESC
            """,
        )
        print("Average charges by smoker status:")
        print(smoker_df.to_string(index=False))
        save_bar_chart(
            smoker_df,
            x="smoker",
            y="avg_charges",
            title="Average insurance charges: smokers vs non-smokers",
            xlabel="Smoker",
            ylabel="Average charges ($)",
            filename="avg_charges_by_smoker.png",
            order=["yes", "no"],
        )

        # --- Chart 2: BMI bands (Q8 logic) --------------------------------
        bmi_df = run_query(
            conn,
            """
            SELECT CASE
                       WHEN bmi < 18.5 THEN 'underweight'
                       WHEN bmi < 25 THEN 'healthy'
                       WHEN bmi < 30 THEN 'overweight'
                       ELSE 'obese'
                   END AS bmi_band,
                   COUNT(*) AS n,
                   AVG(charges) AS avg_charges
            FROM insurance
            GROUP BY bmi_band
            """,
        )
        print("\nAverage charges by BMI band:")
        print(bmi_df.to_string(index=False))
        save_bar_chart(
            bmi_df,
            x="bmi_band",
            y="avg_charges",
            title="Average insurance charges by BMI band",
            xlabel="BMI band",
            ylabel="Average charges ($)",
            filename="avg_charges_by_bmi_band.png",
            order=["underweight", "healthy", "overweight", "obese"],
        )

        # --- Print every query in queries.sql for the README record -------
        print("\n--- Full query results (queries.sql) ---")
        with open("queries.sql", encoding="utf-8") as f:
            sql_text = f.read()
        # Split into statements on semicolons; drop chunks that are only
        # comments (the header block) so Q1 is not swallowed with it.
        statements = []
        for chunk in sql_text.split(";"):
            lines = [
                ln
                for ln in chunk.splitlines()
                if not ln.strip().startswith("--")
            ]
            clean = "\n".join(lines).strip()
            if clean:
                statements.append(clean)
        for i, stmt in enumerate(statements, start=1):
            result = run_query(conn, stmt)
            print(f"\nQ{i} ({len(result)} rows):")
            print(result.to_string(index=False))
    finally:
        conn.close()


if __name__ == "__main__":
    main()
