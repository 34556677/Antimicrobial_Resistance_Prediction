# schemas/report.py

from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class AntibioticResult(BaseModel):
    name: str
    result: str
    probability: float

class BacterialData(BaseModel):
    taxon_id: Optional[str]
    genome_id: Optional[str]
    collection_year: Optional[str]
    isolation_country: Optional[str]
    host_name: Optional[str]
    gc_content: Optional[str]
    isolation_source: Optional[str]
    antibiotics: List[AntibioticResult]

class ReportResponse(BaseModel):
    id: int
    test_id: Optional[str]   
    bacterial_data: BacterialData
    created_at: datetime

    class Config:
        from_attributes = True