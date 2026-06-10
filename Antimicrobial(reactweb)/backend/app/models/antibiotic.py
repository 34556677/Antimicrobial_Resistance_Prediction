from sqlalchemy import Column, Integer, String
from app.database.base import Base

class Antibiotic(Base):
    __tablename__ = "antibiotics"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    model_version = Column(String)
    training_size = Column(Integer)
