"""Print a quick summary of what is in the database."""
import sqlite3

import pandas as pd

from config import DB_PATH

with sqlite3.connect(DB_PATH) as conn:
    total = conn.execute("SELECT COUNT(*) FROM input_data").fetchone()[0]
    done = conn.execute("SELECT COUNT(*) FROM predictions").fetchone()[0]
    print(f"input_data rows: {total}")
    print(f"predictions rows: {done}\n")

    print("Runs (by timestamp):")
    print(pd.read_sql_query("""
        SELECT prediction_timestamp, COUNT(*) AS rows_predicted,
               SUM(prediction = 0) AS malignant, SUM(prediction = 1) AS benign
        FROM predictions GROUP BY prediction_timestamp ORDER BY prediction_timestamp
    """, conn).to_string(index=False))

    print("\nLatest 10 predictions:")
    print(pd.read_sql_query("""
        SELECT p.id, i.mean_radius, i.mean_texture, p.prediction,
               CASE p.prediction WHEN 0 THEN 'malignant' ELSE 'benign' END AS label,
               p.prediction_timestamp
        FROM predictions p JOIN input_data i ON i.id = p.id
        ORDER BY p.id DESC LIMIT 10
    """, conn).to_string(index=False))
