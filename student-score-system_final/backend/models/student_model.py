from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.sql import func

from database import Base


class Student(Base):
    __tablename__ = "student"

    id = Column(Integer, primary_key=True, index=True)

    # 学号
    student_no = Column(String(30), nullable=False, unique=True)

    # 姓名
    name = Column(String(50), nullable=False)

    # 性别
    gender = Column(String(10))

    # 所属班级
    class_id = Column(Integer, ForeignKey("class.id"), nullable=False)

    # 手机号
    phone = Column(String(20))

    # 创建时间
    created_at = Column(DateTime, server_default=func.now())