from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from datetime import datetime

from database import Base


class ScoreWarning(Base):

    __tablename__ = "score_warning"


    id = Column(
        Integer,
        primary_key=True,
        index=True
    )


    student_id = Column(
        Integer,
        ForeignKey("student.id"),
        nullable=False
    )


    subject_id = Column(
        Integer,
        ForeignKey("subject.id"),
        nullable=False
    )


    score_id = Column(
        Integer,
        ForeignKey("score.id"),
        nullable=False
    )


    warning_type = Column(
        String(50)
    )


    warning_message = Column(
        String(255)
    )


    created_at = Column(
        DateTime,
        default=datetime.now
    )