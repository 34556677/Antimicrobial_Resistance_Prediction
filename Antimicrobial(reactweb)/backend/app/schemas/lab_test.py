from pydantic import BaseModel
from typing import Optional

class ManualTestCreate(BaseModel):
    # Numeric
    measurement_value: float
    size: int
    gc_content: float
    collection_year: int
    testing_standard_year: Optional[int]

    # Categorical
    taxon_id: str
    genome_id: str
    measurement: str
    measurement_unit: str
    testing_standard: str
    evidence: str
    ncbi_taxon_id: str
    isolation_source: str
    season: Optional[str]
    isolation_country: str
    host_name: str
    host_health: Optional[str]
    feature_type: str
    plfams: str
    pgfams: str
    product: str
    go_term: Optional[str]


class LabTestOut(ManualTestCreate):
    id: int
    source_type: str

    class Config:
        from_attributes = True
