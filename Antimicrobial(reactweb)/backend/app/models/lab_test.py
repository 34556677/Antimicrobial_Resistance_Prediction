from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.database.base import Base

class LabTest(Base):
    __tablename__ = "lab_tests"

    id = Column(Integer, primary_key=True, index=True)
    technician_id = Column(Integer, ForeignKey("users.id"))

    # Numeric
    measurement_value = Column(Float)
    size = Column(Integer)
    gc_content = Column(Float)
    collection_year = Column(Integer)
    testing_standard_year = Column(Integer, nullable=True)

    # Categorical
    # ADD THESE INSIDE LabTest CLASS

    taxon_id = Column(String)
    genome_id = Column(String)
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
    go_term = Column(String)

    source_type = Column(String, default="manual")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
