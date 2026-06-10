from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.prediction_input import PredictionInput
from app.schemas.prediction_input import PredictionInputCreate, PredictionInputOut

router = APIRouter(prefix="/prediction-input", tags=["Prediction Input"])

@router.post("/", response_model=PredictionInputOut)
def create_input(data: PredictionInputCreate, db: Session = Depends(get_db)):
    new_input = PredictionInput(**data.dict())
    db.add(new_input)
    db.commit()
    db.refresh(new_input)
    return new_input

@router.get("/{input_id}", response_model=PredictionInputOut)
def get_input(input_id: int, db: Session = Depends(get_db)):
    item = db.query(PredictionInput).filter(PredictionInput.id == input_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Input not found")
    return item
