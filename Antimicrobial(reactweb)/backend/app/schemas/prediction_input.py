from pydantic import BaseModel

class PredictionInputCreate(BaseModel):
    measurement_value: float
    size: int
    gc_content: float
    collection_year: int
    testing_standard_year: int

    measurement: str
    measurement_unit: str
    testing_standard: str
    evidence: str
    ncbi_taxon_id: str
    isolation_source: str
    season: str
    isolation_country: str
    host_name: str
    host_health: str
    feature_type: str
    plfams: str
    pgfams: str
    product: str
    go: str


class PredictionInputOut(PredictionInputCreate):
    id: int

    class Config:
        orm_mode = True
