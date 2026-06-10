from pydantic import BaseModel
from typing import List, Dict

class ManualInput(BaseModel):
    measurement_value: float
    size: int
    gc_content: float
    collection_year: int
    testing_standard_year: int = 0
    
    taxon_id: str
    genome_id: str
    measurement: str
    measurement_unit: str
    testing_standard: str
    evidence: str
    ncbi_taxon_id: str
    isolation_source: str
    season: str = ""
    isolation_country: str
    host_name: str
    host_health: str = ""
    feature_type: str
    plfams: str
    pgfams: str
    product: str
    go_term: str

class PredictionRequest(BaseModel):
    antibiotics: List[str]
    input_data: ManualInput

class AntibioticResult(BaseModel):
    antibiotic: str
    prediction: str
    confidence: float
    model_type: str

class PredictionResponse(BaseModel):
    results: List[AntibioticResult]

class SimplePredictionRequest(BaseModel):
    antibiotics: List[str]

class ManualPredictionRequest(BaseModel):
    antibiotics: List[str]
    input_data: ManualInput