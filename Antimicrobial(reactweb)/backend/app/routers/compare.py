from fastapi import APIRouter, HTTPException
from app.schemas.prediction import PredictionRequest
from app.services.prediction_service import run_predictions

router = APIRouter(
    prefix="/compare",
    tags=["Compare Antibiotics"]
)

@router.post("/")
def compare_antibiotics(data: PredictionRequest):
    """
    Compare multiple antibiotics for the same bacteria
    """

    if len(data.antibiotics) < 2:
        raise HTTPException(
            status_code=400,
            detail="At least two antibiotics required for comparison"
        )

    # ⚠️ TEMP features (later from genome data)
    bacteria_features = {
        "gc_content": 51.8,
        "genome_size": 5100000,
        "collection_year": 2022
    }

    predictions = run_predictions(
        bacteria_features=bacteria_features,
        antibiotics=data.antibiotics
    )

    if not predictions:
        raise HTTPException(
            status_code=404,
            detail="No models available for selected antibiotics"
        )

    # Sort by best option (least resistance)
    priority = {
        "Susceptible": 0,
        "Intermediate": 1,
        "Resistant": 2
    }

    predictions.sort(key=lambda x: priority[x["result"]])

    return {
        "best_option": predictions[0],
        "comparison": predictions
    }
