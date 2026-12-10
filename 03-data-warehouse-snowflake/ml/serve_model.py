"""
FastAPI serving endpoint for the trained NYC Taxi tip prediction model.
Replaces: 03-data-warehouse/06-deploying-a-machine-learning-model.md (TF Serving).
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import List

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from scripts.config import MODULE_DIR

app = FastAPI(title="NYC Taxi Tip Prediction API", version="1.0.0")


class TripFeatures(BaseModel):
    passenger_count: int = 1
    trip_distance: float
    PULocationID: str
    DOLocationID: str
    payment_type: str
    fare_amount: float
    tolls_amount: float = 0.0


class PredictRequest(BaseModel):
    instances: List[TripFeatures]


def _get_model():
    model_dir = Path(os.getenv("ML_MODEL_DIR", str(MODULE_DIR / "models")))
    model_path = model_dir / "tip_model.joblib"
    if not model_path.exists():
        raise HTTPException(
            status_code=503,
            detail=f"Model not found at {model_path}. Run ml/train_tip_model.py first.",
        )
    return joblib.load(model_path)


@app.get("/health")
def health():
    model_dir = Path(os.getenv("ML_MODEL_DIR", str(MODULE_DIR / "models")))
    return {"status": "ok", "model_ready": (model_dir / "tip_model.joblib").exists()}


@app.post("/predict")
def predict(req: PredictRequest):
    model = _get_model()
    df = pd.DataFrame([item.model_dump() for item in req.instances])
    preds = model.predict(df)
    return {"predictions": [round(float(p), 4) for p in preds]}
