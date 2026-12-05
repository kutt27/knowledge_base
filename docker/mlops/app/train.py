"""Train an Iris classifier and persist the artifact.

Run as a module:  python -m app.train
"""

import json
import os

import joblib
import sklearn
from sklearn.datasets import load_iris
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

MODEL_DIR = os.environ.get("MODEL_DIR", "model")
MODEL_PATH = os.path.join(MODEL_DIR, "model.joblib")
METADATA_PATH = os.path.join(MODEL_DIR, "metadata.json")


def train() -> dict:
    iris = load_iris()
    feature_names = list(iris.feature_names)
    target_names = list(iris.target_names)

    X_train, X_test, y_train, y_test = train_test_split(
        iris.data,
        iris.target,
        test_size=0.2,
        random_state=42,
        stratify=iris.target,
    )

    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    accuracy = accuracy_score(y_test, model.predict(X_test))

    os.makedirs(MODEL_DIR, exist_ok=True)
    joblib.dump(model, MODEL_PATH)

    metadata = {
        "model": "RandomForestClassifier",
        "sklearn_version": sklearn.__version__,
        "accuracy": round(float(accuracy), 4),
        "feature_names": feature_names,
        "target_names": target_names,
    }
    with open(METADATA_PATH, "w", encoding="utf-8") as fh:
        json.dump(metadata, fh, indent=2)

    return metadata


if __name__ == "__main__":
    meta = train()
    print(f"Trained {meta['model']} on iris, test accuracy={meta['accuracy']}")
    print(f"Artifacts written to {os.path.abspath(MODEL_DIR)}/")
