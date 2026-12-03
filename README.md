# Practical Task 7 - Batch Prediction Pipeline

A batch prediction pipeline that works like a small real-world ML system:

1. **Reads** input data from a database (SQLite, table `input_data`)
2. **Runs** a trained ML model on it (RandomForest classifier)
3. **Stores** the predictions back in the database (table `predictions`)
4. **Runs automatically** on a schedule (every 5 minutes, via APScheduler or cron)

## Dataset and model

- **Dataset:** Breast Cancer Wisconsin (it ships with scikit-learn, so nothing needs downloading). There are 569 samples and 30 numeric features.
- **Task:** binary classification, `0 = malignant`, `1 = benign`.
- **Model:** `StandardScaler` + `RandomForestClassifier(n_estimators=200)`, trained on 80% of the data. **Test accuracy is 0.956.**
- The held-out 20% (114 rows) goes into `input_data`, so the batch job predicts on data the model has never seen.

## Architecture

```
            ┌────────────────────┐
            │ scheduler.py / cron│  every 5 min
            └─────────┬──────────┘
                      ▼
┌──────────────┐   read new rows   ┌──────────────────┐   load   ┌──────────────────┐
│  input_data  │ ────────────────▶ │ batch_predict.py │ ◀─────── │ model/model.joblib│
│  (SQLite)    │                   └────────┬─────────┘          └──────────────────┘
└──────────────┘                            │ write
                                            ▼
                                   ┌──────────────────┐
                                   │   predictions    │
                                   │   (SQLite)       │
                                   └──────────────────┘
```

## Database schema (`data/pipeline.db`)

**input_data** has one column per feature:

| column | type |
|---|---|
| id | INTEGER PRIMARY KEY AUTOINCREMENT |
| mean_radius, mean_texture, … , worst_fractal_dimension (30 columns) | REAL |

**predictions**

| column | type |
|---|---|
| id | INTEGER PRIMARY KEY, references `input_data.id` |
| prediction | INTEGER (0 = malignant, 1 = benign) |
| prediction_timestamp | TEXT (ISO datetime) |

## Project structure

```
├── config.py             # paths, schedule interval
├── dataset.py            # loads the dataset, cleans column names
├── train_model.py        # trains and saves the model -> model/model.joblib
├── init_db.py            # creates tables, loads input data
├── batch_predict.py      # THE BATCH JOB: connect -> read -> load model -> predict -> write
├── scheduler.py          # runs the batch job every 5 minutes (APScheduler)
├── simulate_new_data.py  # inserts new rows to simulate incoming data
├── show_results.py       # prints a summary of the DB
├── cron/crontab.example  # alternative scheduling with cron
├── model/model.joblib    # trained model
├── data/pipeline.db      # SQLite database (with results from a demo run)
├── logs/pipeline.log     # log of every batch run
└── requirements.txt
```

## How the batch job works (`batch_predict.py`)

1. Connects to `data/pipeline.db`.
2. Reads only the rows **without a prediction yet**, using `input_data LEFT JOIN predictions WHERE p.id IS NULL`. Each run therefore processes just the new data, and nothing is predicted twice. Use `--all` to re-predict everything.
3. Loads the trained model from `model/model.joblib`.
4. Generates predictions.
5. Writes `(id, prediction, prediction_timestamp)` into `predictions`, then logs the run to `logs/pipeline.log`.

## How to run

```bash
pip install -r requirements.txt

python train_model.py      # 1. train and save the model
python init_db.py          # 2. create the DB and tables, load input data
python batch_predict.py    # 3. run one batch manually
python show_results.py     #    check the results
```

### Scheduling

**Option A: Python scheduler (works on Windows, macOS and Linux)**

```bash
python scheduler.py                 # runs now, then every 5 minutes (Ctrl+C to stop)
python scheduler.py --simulate      # also inserts 10 new rows before every run (demo)
python scheduler.py --minutes 1     # custom interval
```

**Option B: cron (Linux/macOS)**

```bash
crontab -e
# add (with your path):
*/5 * * * * cd /path/to/batch-prediction-pipeline && /usr/bin/env python3 batch_predict.py >> logs/cron.log 2>&1
```

## Example output

From the demo run (`scheduler.py --simulate`). New rows arrive, and every scheduled run predicts only the new rows:

```
Batch job started
Read 114 input rows to predict
Model loaded from model/model.joblib
Wrote 114 predictions (malignant=41, benign=73). Batch job finished
...
Simulated 10 new input rows
Batch job started
Read 10 input rows to predict
Wrote 10 predictions (malignant=2, benign=8). Batch job finished
```

`python show_results.py`:

```
input_data rows: 164
predictions rows: 164

Runs (by timestamp):
prediction_timestamp  rows_predicted  malignant  benign
 2026-12-03T21:41:42             114         41      73
 2026-12-03T21:41:44              20          5      15
 2026-12-03T21:41:59              10          2       8
 2026-12-03T21:42:14              10          3       7
 2026-12-03T21:42:29              10          4       6
```
