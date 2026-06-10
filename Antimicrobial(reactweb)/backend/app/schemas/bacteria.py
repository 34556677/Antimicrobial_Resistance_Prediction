from pydantic import BaseModel
from typing import Optional

class BacteriaSearch(BaseModel):
    genome_id: Optional[str] = None
    organism_name: Optional[str] = None

class BacteriaOut(BaseModel):
    name: str
    taxonomy: str
    diseases: list[str]
    prevention: list[str]
