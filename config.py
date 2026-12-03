"""Shared settings for the batch prediction pipeline."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# SQLite database file (created by init_db.py)
DB_PATH = BASE_DIR / "data" / "pipeline.db"

# Trained model file (created by train_model.py)
MODEL_PATH = BASE_DIR / "model" / "model.joblib"

# Log file written by batch_predict.py
LOG_PATH = BASE_DIR / "logs" / "pipeline.log"

# How often the scheduler runs the batch job (minutes)
SCHEDULE_MINUTES = 5

# How many new rows simulate_new_data.py adds per call
NEW_ROWS_PER_RUN = 10
