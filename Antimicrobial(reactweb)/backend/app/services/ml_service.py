import joblib
import os
import numpy as np

MODEL_DIR = "app/ml_models"

LABEL_MAP = {
    0: "Susceptible",
    1: "Intermediate",
    2: "Resistant"
}

def predict_antibiotic(antibiotic: str, X):
    fname = antibiotic.lower().replace(" ", "_") + ".pkl"
    path = os.path.join(MODEL_DIR, fname)

    if not os.path.exists(path):
        raise FileNotFoundError(f"Model not found for {antibiotic}")

    bundle = joblib.load(path)

    model_type = bundle["type"]
    model = bundle["model"]

    if model_type != "single_class":
        scaler = bundle["scaler"]
        X = scaler.transform(X)

    probs = model.predict_proba(X)[0]
    pred_class = int(np.argmax(probs))

    return {
        "prediction": LABEL_MAP[pred_class],
        "confidence": float(np.max(probs)),
        "model_type": model_type
    }
