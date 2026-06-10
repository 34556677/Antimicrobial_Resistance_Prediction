from sqlalchemy import Column, Integer, String, Float, JSON, DateTime
from sqlalchemy.sql import func
from app.database.base import Base

class PredictionInput(Base):
    __tablename__ = "prediction_inputs"

    id = Column(Integer, primary_key=True, index=True)

    # numeric
    measurement_value = Column(Float)
    size = Column(Integer)
    gc_content = Column(Float)
    collection_year = Column(Integer)
    testing_standard_year = Column(Integer)

    # categorical (stored as raw text for now)
    measurement = Column(String)
    measurement_unit = Column(String)
    testing_standard = Column(String)
    evidence = Column(String)
    ncbi_taxon_id = Column(String)
    isolation_source = Column(String)
    season = Column(String)
    isolation_country = Column(String)
    host_name = Column(String)
    host_health = Column(String)
    feature_type = Column(String)
    plfams = Column(String)
    pgfams = Column(String)
    product = Column(String)
    go = Column(String)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
