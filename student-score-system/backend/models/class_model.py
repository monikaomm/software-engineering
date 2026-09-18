from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func

from database import Base


class Class(Base):
    __tablename__ = "class"

    id = Column(Integer, primary_key=True, index=True)
    class_name = Column(String(50), nullable=False)
    grade = Column(String(30))
    teacher = Column(String(50))
    created_at = Column(DateTime, server_default=func.now())