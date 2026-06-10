from app.services.ml_service import predict_antibiotic

def run_predictions(bacteria_features: dict, antibiotics: list[str]):
    results = []

    for ab in antibiotics:
        res = predict_antibiotic(ab, bacteria_features)
        if res:
            results.append(res)

    return results
