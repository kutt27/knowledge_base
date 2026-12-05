"""Serve the trained Iris model over HTTP.

The model is baked into the image at build time by app/train.py, so this
process only loads an artifact and answers requests. It never trains.
"""

import json
import os

import joblib
from fastapi import FastAPI
from pydantic import BaseModel

MODEL_DIR = os.environ.get("MODEL_DIR", "model")
MODEL_PATH = os.path.join(MODEL_DIR, "model.joblib")
METADATA_PATH = os.path.join(MODEL_DIR, "metadata.json")

app = FastAPI(title="Iris classifier")

model = joblib.load(MODEL_PATH)
with open(METADATA_PATH, encoding="utf-8") as fh:
    metadata = json.load(fh)


class Measurement(BaseModel):
    sepal_length: float
    sepal_width: float
    petal_length: float
    petal_width: float


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "model": metadata["model"], "version": metadata["sklearn_version"]}


@app.get("/metadata")
def get_metadata() -> dict:
    return metadata


@app.post("/predict")
def predict(measurement: Measurement) -> dict:
    features = [[
        measurement.sepal_length,
        measurement.sepal_width,
        measurement.petal_length,
        measurement.petal_width,
    ]]
    index = int(model.predict(features)[0])
    probabilities = model.predict_proba(features)[0]
    return {
        "species": metadata["target_names"][index],
        "confidence": round(float(probabilities[index]), 4),
    }
