import joblib
import os

ENCODER_PATH = "app/ml_models/feature_encoders.pkl"

_encoders = None

def get_encoders():
    global _encoders
    if _encoders is None:
        if not os.path.exists(ENCODER_PATH):
            raise FileNotFoundError("Encoders not found")
        _encoders = joblib.load(ENCODER_PATH)
    return _encoders
