"""Simulate new data arriving in the database (like a real system).

Takes random rows from the dataset, adds small noise, and inserts them
into input_data. The next scheduled batch run will pick them up.

Usage: python simulate_new_data.py [N]
"""
import sqlite3
import sys

import numpy as np

from config import DB_PATH, NEW_ROWS_PER_RUN
from dataset import load_dataset


def add_rows(n: int = NEW_ROWS_PER_RUN) -> int:
    X, _ = load_dataset()
    sample = X.sample(n=n).reset_index(drop=True)
    noise = np.random.normal(0, 0.02, sample.shape)  # +-2% noise
    sample = (sample * (1 + noise)).clip(lower=0)

    with sqlite3.connect(DB_PATH) as conn:
        sample.to_sql("input_data", conn, if_exists="append", index=False)
    return n


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else NEW_ROWS_PER_RUN
    print(f"Inserted {add_rows(n)} new rows into input_data")
