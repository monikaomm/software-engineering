from sqlalchemy import Column, Integer, String, DECIMAL, DateTime
from datetime import datetime

from database import Base


class Subject(Base):
    __tablename__ = "subject"

    id = Column(Integer, primary_key=True, index=True)
    subject_name = Column(String(50), nullable=False)
    full_score = Column(DECIMAL(6, 2), default=100)
    created_at = Column(DateTime, default=datetime.now)