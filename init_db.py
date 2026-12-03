"""Create the SQLite database with the two required tables and load input data.

Tables:
  input_data  (id, <one column per feature>)
  predictions (id, prediction, prediction_timestamp)

predictions.id refers to input_data.id, so every prediction can be joined
back to the row it was made for.
"""
import sqlite3

from config import DB_PATH
from dataset import feature_columns
from train_model import split


def create_tables(conn: sqlite3.Connection) -> None:
    features = feature_columns()
    feature_sql = ",\n    ".join(f"{col} REAL NOT NULL" for col in features)

    conn.executescript(f"""
DROP TABLE IF EXISTS predictions;
DROP TABLE IF EXISTS input_data;

CREATE TABLE input_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    {feature_sql}
);

CREATE TABLE predictions (
    id INTEGER PRIMARY KEY REFERENCES input_data(id),
    prediction INTEGER NOT NULL,
    prediction_timestamp TEXT NOT NULL
);
""")


def load_input_data(conn: sqlite3.Connection) -> int:
    _, X_test, _, _ = split()
    X_test.to_sql("input_data", conn, if_exists="append", index=False)
    return len(X_test)


def main() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        create_tables(conn)
        n = load_input_data(conn)
    print(f"Database created at {DB_PATH}")
    print(f"Loaded {n} rows into input_data; predictions table is empty.")


if __name__ == "__main__":
    main()
