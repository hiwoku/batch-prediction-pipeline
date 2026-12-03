"""Batch prediction job.

Steps:
  1. connect to the database
  2. read input rows that do not have a prediction yet
  3. load the trained model
  4. generate predictions
  5. write results into the predictions table

Run once:            python batch_predict.py
Re-predict all rows: python batch_predict.py --all
"""
import argparse
import logging
import sqlite3
from datetime import datetime

import joblib
import pandas as pd

from config import DB_PATH, LOG_PATH, MODEL_PATH

LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[logging.FileHandler(LOG_PATH, encoding="utf-8"), logging.StreamHandler()],
)
log = logging.getLogger("batch_predict")


def read_input(conn: sqlite3.Connection, all_rows: bool) -> pd.DataFrame:
    if all_rows:
        query = "SELECT * FROM input_data"
    else:
        query = """
            SELECT i.* FROM input_data i
            LEFT JOIN predictions p ON p.id = i.id
            WHERE p.id IS NULL
        """
    return pd.read_sql_query(query, conn)


def write_predictions(conn: sqlite3.Connection, ids, preds) -> None:
    ts = datetime.now().isoformat(timespec="seconds")
    rows = [(int(i), int(p), ts) for i, p in zip(ids, preds)]
    conn.executemany(
        "INSERT OR REPLACE INTO predictions (id, prediction, prediction_timestamp) VALUES (?, ?, ?)",
        rows,
    )
    conn.commit()


def run(all_rows: bool = False) -> int:
    log.info("Batch job started")
    try:
        with sqlite3.connect(DB_PATH) as conn:
            df = read_input(conn, all_rows)
            log.info("Read %d input rows to predict", len(df))
            if df.empty:
                log.info("Nothing new to predict. Batch job finished")
                return 0

            bundle = joblib.load(MODEL_PATH)
            model, features = bundle["model"], bundle["features"]
            log.info("Model loaded from %s", MODEL_PATH)

            preds = model.predict(df[features])
            write_predictions(conn, df["id"], preds)

        log.info("Wrote %d predictions (malignant=%d, benign=%d). Batch job finished",
                 len(preds), int((preds == 0).sum()), int((preds == 1).sum()))
        return len(preds)
    except Exception:
        log.exception("Batch job failed")
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--all", action="store_true", help="re-predict every row, not only new ones")
    run(all_rows=parser.parse_args().all)
