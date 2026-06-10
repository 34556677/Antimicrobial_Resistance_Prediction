from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from app.database.base import Base


class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)

    test_id = Column(Integer, ForeignKey("lab_tests.id"))
    antibiotic = Column(String)
    prediction = Column(String)
    probability = Column(Float)

    test = relationship("LabTest", backref="predictions")
