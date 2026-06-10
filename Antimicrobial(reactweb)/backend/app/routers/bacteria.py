from fastapi import APIRouter
from app.schemas.bacteria import BacteriaSearch
from app.services.bacteria_service import fetch_bacteria_by_id

router = APIRouter(prefix="/bacteria", tags=["Bacteria"])

@router.post("/search")
def search_bacteria(data: BacteriaSearch):
    if data.genome_id:
        return fetch_bacteria_by_id(data.genome_id)
    return {"error": "No input provided"}
