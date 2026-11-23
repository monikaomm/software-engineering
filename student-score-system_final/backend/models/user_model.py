from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String

from database import Base


class User(Base):
    """系统登录账号。

    表名用 sys_user，跟学生表（student）区分开：
    这里的「用户」是能进后台的人（管理员 / 教师），
    不是被管理的业务数据。
    """

    __tablename__ = "sys_user"

    id = Column(Integer, primary_key=True, index=True)

    # 登录名：唯一，登录时用它
    username = Column(String(50), unique=True, nullable=False, index=True)

    # pbkdf2_sha256$... 摘要，明文密码不落库
    password_hash = Column(String(200), nullable=False)

    # 显示名 / 姓名
    real_name = Column(String(50), nullable=False, default="")

    # admin = 管理员（可进用户管理、操作日志）
    # teacher = 教师（只能用成绩相关功能）
    role = Column(String(20), nullable=False, default="teacher")

    # active = 正常，disabled = 已停用（停用后不能登录）
    status = Column(String(20), nullable=False, default="active")

    phone = Column(String(30))
    email = Column(String(100))
    remark = Column(String(200))

    last_login_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
