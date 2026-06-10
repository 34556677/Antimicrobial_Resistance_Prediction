import os
import joblib
import pandas as pd

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.lab_test import LabTest
from app.models.prediction import Prediction
from app.core.dependencies import get_current_user
from app.schemas.prediction import PredictionRequest
from pydantic import BaseModel
from typing import List

router = APIRouter(prefix="/dashboard/tab_tech/predictions", tags=["Predictions"])

MODEL_DIR = "app/ml_models"
ENCODER_PATH = os.path.join(MODEL_DIR, "feature_encoders.pkl")

REVERSE_LABEL_MAP = {
    0: "Susceptible",
    1: "Intermediate",
    2: "Resistant"
}

# --------------------------------------------------------
# Simple request for existing test prediction
# --------------------------------------------------------
class SimplePredictionRequest(BaseModel):
    antibiotics: List[str]

# --------------------------------------------------------
# List all available antibiotics
# --------------------------------------------------------
@router.get("/antibiotics")
def get_available_antibiotics(current_user=Depends(get_current_user)):
    if not os.path.exists(MODEL_DIR):
        raise HTTPException(status_code=500, detail="Model directory not found")

    files = os.listdir(MODEL_DIR)
    antibiotics = [
        f.replace(".pkl", "")
        for f in files
        if f.endswith(".pkl") and f not in ["feature_encoders.pkl"]
    ]
    antibiotics.sort()
    return {"antibiotics": antibiotics}

# --------------------------------------------------------
# Run prediction for EXISTING lab test
# --------------------------------------------------------
@router.post("/{test_id}")
def run_prediction_existing(
    test_id: int,
    request: SimplePredictionRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    test = db.query(LabTest).filter(LabTest.id == test_id).first()
    if not test:
        raise HTTPException(status_code=404, detail="Test not found")

    test_dict = test.__dict__.copy()
    test_dict.pop("_sa_instance_state", None)

    df = pd.DataFrame([test_dict])
    df.drop(columns=["id", "technician_id", "source_type"], errors="ignore", inplace=True)

    return run_models(df, request.antibiotics, test_id=test_id, db=db)

# --------------------------------------------------------
# Run prediction for MANUAL input
# --------------------------------------------------------
@router.post("/manual")
def run_prediction_manual(
    request: PredictionRequest,
    current_user=Depends(get_current_user)
):
    df = pd.DataFrame([request.input_data.dict()])
    return run_models(df, request.antibiotics)

# --------------------------------------------------------
# Core model execution logic
# --------------------------------------------------------
def run_models(df, antibiotics, test_id=None, db=None):

    if not os.path.exists(ENCODER_PATH):
        raise HTTPException(status_code=500, detail="Encoders not found")

    encoders = joblib.load(ENCODER_PATH)

    results = []

    for antibiotic in antibiotics:

        model_path = os.path.join(MODEL_DIR, f"{antibiotic.lower()}.pkl")
        if not os.path.exists(model_path):
            print(f"⚠ Model not found for {antibiotic}")
            continue

        model_data = joblib.load(model_path)
        model = model_data["model"]
        model_type = model_data.get("type", "single_class")

        X = df.copy()

        # ==================================================
        # COLUMN MAPPING (DB → TRAINING DATASET)
        # ==================================================
        COLUMN_MAPPING = {
            "taxon_id": "Taxon ID",
            "genome_id": "Genome ID",
            "collection_year": "Collection Year",
            "testing_standard_year": "Testing Standard Year",
            "measurement_value": "Measurement Value",
            "size": "Size",
            "gc_content": "GC Content",
            "measurement": "Measurement",
            "measurement_unit": "Measurement Unit",
            "testing_standard": "Testing Standard",
            "evidence": "Evidence",
            "ncbi_taxon_id": "NCBI Taxon ID",
            "plfams": "PATRIC genus-specific families (PLfams)",
            "pgfams": "PATRIC cross-genus families (PGfams)",
            "isolation_source": "Isolation Source",
            "season": "Season",
            "isolation_country": "Isolation Country",
            "host_name": "Host Name",
            "host_health": "Host Health",
            "feature_type": "Feature Type",
            "product": "Product",
            "go_term": "GO",
        }

        # 1️⃣ Rename columns
        X = X.rename(columns=COLUMN_MAPPING)

        # 2️⃣ Drop DB-only columns
        X = X.drop(columns=["created_at"], errors="ignore")

        # 3️⃣ Apply encoders AFTER rename
        for col, encoder in encoders.items():
            if col in X.columns:

        # Convert to string
               X[col] = X[col].astype(str)

        # Replace empty / null values
               X[col] = X[col].replace(["", "None", "nan", "NaN"], "Unknown")

        # Handle unseen labels safely
               X[col] = X[col].apply(
               lambda x: x if x in encoder.classes_ else "Unknown"
                )

        # If "Unknown" was never in training, use first known class
               if "Unknown" not in encoder.classes_:
                   X[col] = X[col].apply(
                   lambda x: x if x in encoder.classes_ else encoder.classes_[0]
            )

               X[col] = encoder.transform(X[col])

        # 4️⃣ Align + Scale using SCALER
        if model_type != "single_class" and "scaler" in model_data:
           scaler = model_data["scaler"]

           expected_features = list(scaler.feature_names_in_)

           print("\n----- DEBUG FEATURE CHECK -----")
           print("Expected:", expected_features)
           print("Incoming:", X.columns.tolist())

           X = X.reindex(columns=expected_features)

    # 🔥 CRITICAL FIX — HANDLE NaN VALUES
           X = X.fillna(0)
           
           print("Final Used:", X.columns.tolist())
           print("Any NaN left?:", X.isna().sum().sum())
           print("--------------------------------\n")

           X = scaler.transform(X)

        # 5️⃣ Predict
        prediction = model.predict(X)[0]

        if model_type != "single_class" and hasattr(model, "predict_proba"):
            probs = model.predict_proba(X)[0]
            max_prob = float(max(probs))
        else:
            max_prob = 1.0

        prediction_label = REVERSE_LABEL_MAP.get(int(prediction), str(prediction))

        # ==================================================
        # Save to DB (existing test mode)
        # ==================================================
        if test_id and db:
            existing_record = db.query(Prediction).filter(
                Prediction.test_id == test_id,
                Prediction.antibiotic == antibiotic
            ).first()

            if existing_record:
                existing_record.prediction = prediction_label
                existing_record.probability = round(max_prob, 4)
                db.commit()
                db.refresh(existing_record)
                record = existing_record
            else:
                record = Prediction(
                    test_id=test_id,
                    antibiotic=antibiotic,
                    prediction=prediction_label,
                    probability=round(max_prob, 4)
                )
                db.add(record)
                db.commit()
                db.refresh(record)

            results.append({
                "id": record.id,
                "antibiotic": record.antibiotic,
                "prediction": record.prediction,
                "probability": record.probability
            })

        # ==================================================
        # Manual mode
        # ==================================================
        else:
            results.append({
                "antibiotic": antibiotic,
                "prediction": prediction_label,
                "probability": round(max_prob, 4)
            })

    return {"results": results}

# --------------------------------------------------------
# Get all predictions for a given test
# --------------------------------------------------------
@router.get("/{test_id}")
def get_predictions(
    test_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    predictions = db.query(Prediction).filter(Prediction.test_id == test_id).all()

    if not predictions:
        raise HTTPException(status_code=404, detail="No predictions found for this test")

    return {
        "results": [
            {
                "id": p.id,
                "antibiotic": p.antibiotic,
                "prediction": p.prediction,
                "probability": p.probability
            }
            for p in predictions
        ]
    }