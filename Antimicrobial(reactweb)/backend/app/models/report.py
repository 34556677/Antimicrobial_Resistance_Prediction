# models/report.py

from sqlalchemy import Column, Integer, DateTime, JSON
from sqlalchemy.sql import func
from app.database.base import Base
from sqlalchemy import Column, Integer, String, DateTime, func


class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    test_id = Column(String, nullable=True)          # ✅ new column
    bacterial_data = Column(JSON, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())