# -*- coding: utf-8 -*-
"""
操作日志的归类与落库。

和接口本身解耦：中间件只管「请求进 / 响应出」，这里负责
把一次请求翻译成一句人话（哪个模块、做了什么），然后写一张表。

日志写失败绝不影响业务 —— 整段都包在 try 里，
数据库写不进去最多丢一条日志，不能让人家的成绩录入失败。
"""

from datetime import datetime

from database import SessionLocal
from models.operation_log_model import OperationLog


# 接口前缀 → 模块名。按最长的前缀匹配，所以 /api/admin/users 不会被
# 更短的 /api/admin 抢走。
MODULE_RULES = [
    ("/api/auth", "登录认证"),
    ("/api/admin/users", "用户管理"),
    ("/api/admin/logs", "操作日志"),
    ("/api/admin", "系统管理"),
    ("/api/students", "学生管理"),
    ("/api/classes", "班级管理"),
    ("/api/subjects", "科目管理"),
    ("/api/scores", "成绩管理"),
    ("/api/batch-scores", "批量录入"),
    ("/api/statistics", "统计分析"),
    ("/api/rankings", "成绩排名"),
    ("/api/ranking", "成绩排名"),
    ("/api/warnings", "成绩预警"),
    ("/api/import", "数据导入"),
]


# 请求方法 → 动作名
ACTION_RULES = {
    "POST": "新增",
    "PUT": "修改",
    "PATCH": "修改",
    "DELETE": "删除",
}


def module_of(path: str) -> str:
    """把请求路径翻译成模块名。"""

    best = ""

    for prefix, name in MODULE_RULES:

        if path.startswith(prefix) and len(prefix) > len(best):
            best = prefix
            module = name

    return module if best else "其它"


def action_of(method: str) -> str:
    return ACTION_RULES.get(method.upper(), "访问")


def client_ip(request) -> str:
    """取真实来源 IP：经过反向代理时优先 X-Forwarded-For。"""

    forwarded = request.headers.get("x-forwarded-for")

    if forwarded:
        return forwarded.split(",")[0].strip()

    if request.client and request.client.host:
        return request.client.host

    return ""


def write_log(
    *,
    username: str = "",
    real_name: str = "",
    role: str = "",
    module: str,
    action: str,
    target: str = "",
    detail: str = "",
    status: str = "success",
    ip: str = "",
    user_agent: str = "",
    duration_ms: int = 0,
    created_at: datetime | None = None,
) -> None:
    """写一条操作日志。任何异常都吞掉。"""

    session = None

    try:

        session = SessionLocal()

        session.add(
            OperationLog(
                username=username or "",
                real_name=real_name or "",
                role=role or "",
                module=module,
                action=action,
                target=(target or "")[:120],
                detail=(detail or "")[:500],
                status=status,
                ip=(ip or "")[:60],
                user_agent=(user_agent or "")[:200],
                duration_ms=int(duration_ms or 0),
                created_at=created_at or datetime.now(),
            )
        )

        session.commit()

    except Exception:

        if session is not None:
            try:
                session.rollback()
            except Exception:
                pass

    finally:

        if session is not None:
            try:
                session.close()
            except Exception:
                pass
