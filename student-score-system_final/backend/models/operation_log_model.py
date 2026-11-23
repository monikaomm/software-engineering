from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String

from database import Base


class OperationLog(Base):
    """操作日志（第四次作业的内容，接进期末项目）。

    由中间件自动写入：只要有人对后端发起「写」请求，
    就记一条是谁、在哪个模块、做了什么、成功与否、耗时多少。

    字段刻意保持扁平（不存 JSON），这样后台的筛选、分页、
    导出都能直接用 SQL 做，SQLite 和 MySQL 行为也一致。
    """

    __tablename__ = "sys_operation_log"

    id = Column(Integer, primary_key=True, index=True)

    # 谁操作的
    username = Column(String(50), index=True)
    real_name = Column(String(50))
    role = Column(String(20))

    # 哪个模块（学生管理 / 成绩管理 / 用户管理 …）
    module = Column(String(50), index=True)

    # 什么动作（登录 / 新增 / 修改 / 删除 / 导出）
    action = Column(String(30), index=True)

    # 操作对象，例如「学生 #12」「班级 #3」
    target = Column(String(120))

    # 补充说明：请求路径、查询串，或失败原因
    detail = Column(String(500))

    # success / failed
    status = Column(String(20), default="success", index=True)

    ip = Column(String(60))
    user_agent = Column(String(200))

    duration_ms = Column(Integer, default=0)

    created_at = Column(DateTime, default=datetime.now, index=True)
