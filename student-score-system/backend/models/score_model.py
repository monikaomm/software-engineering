from sqlalchemy import (
    Column,
    Integer,
    DECIMAL,
    DateTime,
    ForeignKey,
    UniqueConstraint,
)
from datetime import datetime

from database import Base


class Score(Base):
    __tablename__ = "score"

    # 同一个学生的同一科只能有一条成绩。
    # MySQL 那份库里本来就建了这个唯一索引；写进模型是为了让
    # SQLite（自动建表）也有同样的约束。
    __table_args__ = (
        UniqueConstraint(
            "student_id",
            "subject_id",
            name="uk_student_subject"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("student.id"), nullable=False)
    subject_id = Column(Integer, ForeignKey("subject.id"), nullable=False)
    score = Column(DECIMAL(6, 2), nullable=False)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now
    )
