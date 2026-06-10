from pydantic import BaseModel

class AntibioticPrediction(BaseModel):
    antibiotic: str
    result: str  # Susceptible / Intermediate / Resistant
    confidence: float
    model_version: str
    training_size: int
