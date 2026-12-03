"""Train the ML model and save it to model/model.joblib.

The model is trained on 80% of the dataset. The other 20% (the test split)
is what init_db.py puts into the input_data table, so the batch job
predicts on data the model has never seen.
"""
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from config import MODEL_PATH
from dataset import load_dataset

RANDOM_STATE = 42


def split():
    X, y = load_dataset()
    return train_test_split(X, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y)


def main() -> None:
    X_train, X_test, y_train, y_test = split()

    model = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", RandomForestClassifier(n_estimators=200, random_state=RANDOM_STATE)),
    ])
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    print(f"Test accuracy: {accuracy_score(y_test, y_pred):.4f}")
    print(classification_report(y_test, y_pred, target_names=["malignant", "benign"]))

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": model, "features": list(X_train.columns)}, MODEL_PATH)
    print(f"Model saved to {MODEL_PATH}")


if __name__ == "__main__":
    main()
