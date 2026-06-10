from sqlalchemy import Column, Integer, String, Text
from app.database.base import Base

class Bacteria(Base):
    __tablename__ = "bacteria"

    id = Column(Integer, primary_key=True, index=True)
    genome_id = Column(String, index=True)
    name = Column(String, index=True)

    taxonomy = Column(Text)
    disease_info = Column(Text)
    prevention = Column(Text)
