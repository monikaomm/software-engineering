# -*- coding: utf-8 -*-
"""
后台管理员接口：账号管理 + 操作日志 + 概览。

第二次作业（用户管理：列表 / 查询 / 分页 / 删除）和
第四次作业（操作日志：筛选 / 分页 / 状态标记）都收在这里，
只是数据从 mockjs 换成了真的 SQLite。

整个 /api/admin 前缀在 middleware.py 里已经限定为管理员可访问，
所以下面这些接口不用再各自判断角色。
"""

from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from audit import write_log  # noqa: F401  （保留：后台操作也走统一日志表）
from database import get_db
from models.class_model import Class
from models.operation_log_model import OperationLog
from models.score_model import Score
from models.student_model import Student
from models.subject_model import Subject
from models.user_model import User
from security import hash_password


router = APIRouter(prefix="/api/admin", tags=["后台管理"])


ROLES = {"admin": "管理员", "teacher": "教师"}
STATUSES = {"active": "正常", "disabled": "已停用"}


def _user_dict(user: User) -> dict:
    """给前端的用户对象 —— 永远不带 password_hash。"""

    return {
        "id": user.id,
        "username": user.username,
        "real_name": user.real_name or "",
        "role": user.role,
        "role_label": ROLES.get(user.role, user.role),
        "status": user.status,
        "status_label": STATUSES.get(user.status, user.status),
        "phone": user.phone or "",
        "email": user.email or "",
        "remark": user.remark or "",
        "last_login_at": user.last_login_at.isoformat() if user.last_login_at else None,
        "created_at": user.created_at.isoformat() if user.created_at else None,
    }


# ============================================================
# 账号管理
# ============================================================

@router.get("/users")
def list_users(
    page: int = 1,
    page_size: int = 10,
    keyword: str = "",
    role: str = "",
    status: str = "",
    db: Session = Depends(get_db),
):

    page = max(1, page)
    page_size = min(100, max(1, page_size))

    query = db.query(User)

    keyword = (keyword or "").strip()

    if keyword:
        like = f"%{keyword}%"
        query = query.filter(
            or_(
                User.username.like(like),
                User.real_name.like(like),
                User.phone.like(like),
            )
        )

    if role:
        query = query.filter(User.role == role)

    if status:
        query = query.filter(User.status == status)

    total = query.count()

    rows = (
        query.order_by(User.id.asc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return {
        "items": [_user_dict(u) for u in rows],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


class UserBody(BaseModel):
    username: str = ""
    password: str = ""
    real_name: str = ""
    role: str = "teacher"
    status: str = "active"
    phone: str = ""
    email: str = ""
    remark: str = ""


@router.post("/users")
def create_user(body: UserBody, db: Session = Depends(get_db)):

    username = (body.username or "").strip()

    if not username:
        return {"success": False, "message": "请填写登录名。"}

    if len(body.password or "") < 6:
        return {"success": False, "message": "初始密码至少 6 位。"}

    if db.query(User).filter(User.username == username).first():
        return {"success": False, "message": "这个登录名已经被占用了。"}

    if body.role not in ROLES:
        return {"success": False, "message": "角色只能是管理员或教师。"}

    user = User(
        username=username,
        password_hash=hash_password(body.password),
        real_name=(body.real_name or "").strip(),
        role=body.role,
        status=body.status if body.status in STATUSES else "active",
        phone=(body.phone or "").strip(),
        email=(body.email or "").strip(),
        remark=(body.remark or "").strip(),
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return {"success": True, "message": "账号已创建。", "user": _user_dict(user)}


@router.put("/users/{user_id}")
def update_user(
    user_id: int,
    body: UserBody,
    request: Request,
    db: Session = Depends(get_db),
):

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        return {"success": False, "message": "账号不存在。"}

    info = getattr(request.state, "user", None) or {}

    if body.role and body.role not in ROLES:
        return {"success": False, "message": "角色只能是管理员或教师。"}

    # 不允许把自己降级或停用，否则可能把后台锁死
    if user.id == int(info.get("uid") or 0):
        if body.role and body.role != user.role:
            return {"success": False, "message": "不能修改自己的角色。"}
        if body.status and body.status != "active":
            return {"success": False, "message": "不能停用当前登录的账号。"}

    # 至少留一个启用状态的管理员
    if user.role == "admin" and body.role == "teacher":
        admins = db.query(User).filter(
            User.role == "admin",
            User.status == "active",
        ).count()
        if admins <= 1:
            return {"success": False, "message": "系统至少需要保留一个管理员。"}

    user.real_name = (body.real_name or "").strip()
    user.role = body.role or user.role
    user.status = body.status if body.status in STATUSES else user.status
    user.phone = (body.phone or "").strip()
    user.email = (body.email or "").strip()
    user.remark = (body.remark or "").strip()

    if body.password:
        if len(body.password) < 6:
            return {"success": False, "message": "密码至少 6 位。"}
        user.password_hash = hash_password(body.password)

    db.commit()
    db.refresh(user)

    return {"success": True, "message": "账号已更新。", "user": _user_dict(user)}


@router.delete("/users/{user_id}")
def delete_user(user_id: int, request: Request, db: Session = Depends(get_db)):

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        return {"success": False, "message": "账号不存在。"}

    info = getattr(request.state, "user", None) or {}

    if user.id == int(info.get("uid") or 0):
        return {"success": False, "message": "不能删除当前登录的账号。"}

    if user.role == "admin":
        admins = db.query(User).filter(
            User.role == "admin",
            User.status == "active",
        ).count()
        if admins <= 1:
            return {"success": False, "message": "系统至少需要保留一个管理员。"}

    db.delete(user)
    db.commit()

    return {"success": True, "message": "账号已删除。"}


@router.post("/users/{user_id}/reset-password")
def reset_password(user_id: int, db: Session = Depends(get_db)):

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        return {"success": False, "message": "账号不存在。"}

    default_password = "123456"

    user.password_hash = hash_password(default_password)
    db.commit()

    return {
        "success": True,
        "message": f"密码已重置为 {default_password}。",
        "password": default_password,
    }


# ============================================================
# 操作日志
# ============================================================

def _parse_date(value: str, end_of_day: bool = False):

    if not value:
        return None

    for pattern in ("%Y-%m-%d", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S"):

        try:
            parsed = datetime.strptime(value, pattern)
            break
        except ValueError:
            continue
    else:
        return None

    if end_of_day and pattern == "%Y-%m-%d":
        parsed = parsed + timedelta(days=1) - timedelta(seconds=1)

    return parsed


@router.get("/logs")
def list_logs(
    page: int = 1,
    page_size: int = 15,
    keyword: str = "",
    module: str = "",
    action: str = "",
    status: str = "",
    start: str = "",
    end: str = "",
    db: Session = Depends(get_db),
):

    page = max(1, page)
    page_size = min(200, max(1, page_size))

    query = db.query(OperationLog)

    keyword = (keyword or "").strip()

    if keyword:
        like = f"%{keyword}%"
        query = query.filter(
            or_(
                OperationLog.username.like(like),
                OperationLog.real_name.like(like),
                OperationLog.detail.like(like),
                OperationLog.target.like(like),
            )
        )

    if module:
        query = query.filter(OperationLog.module == module)

    if action:
        query = query.filter(OperationLog.action == action)

    if status:
        query = query.filter(OperationLog.status == status)

    start_at = _parse_date(start)
    end_at = _parse_date(end, end_of_day=True)

    if start_at:
        query = query.filter(OperationLog.created_at >= start_at)

    if end_at:
        query = query.filter(OperationLog.created_at <= end_at)

    total = query.count()

    rows = (
        query.order_by(OperationLog.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    items = [
        {
            "id": row.id,
            "username": row.username or "",
            "real_name": row.real_name or "",
            "role": row.role or "",
            "module": row.module,
            "action": row.action,
            "target": row.target or "",
            "detail": row.detail or "",
            "status": row.status,
            "ip": row.ip or "",
            "duration_ms": row.duration_ms or 0,
            "created_at": row.created_at.isoformat() if row.created_at else None,
        }
        for row in rows
    ]

    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.get("/logs/options")
def log_options(db: Session = Depends(get_db)):
    """筛选下拉的可选值：库里真实出现过的模块和动作。"""

    modules = [
        row[0]
        for row in db.query(OperationLog.module)
        .filter(OperationLog.module.isnot(None))
        .distinct()
        .all()
    ]

    actions = [
        row[0]
        for row in db.query(OperationLog.action)
        .filter(OperationLog.action.isnot(None))
        .distinct()
        .all()
    ]

    return {
        "modules": sorted(m for m in modules if m),
        "actions": sorted(a for a in actions if a),
    }


@router.delete("/logs/clear")
def clear_logs(before_days: int = 0, db: Session = Depends(get_db)):
    """清空日志。before_days>0 时只清那么久以前的。"""

    query = db.query(OperationLog)

    if before_days > 0:
        query = query.filter(
            OperationLog.created_at
            < datetime.now() - timedelta(days=before_days)
        )

    deleted = query.delete(synchronize_session=False)

    db.commit()

    return {"success": True, "message": f"已清理 {deleted} 条日志。", "deleted": deleted}


# ============================================================
# 概览
# ============================================================

@router.get("/overview")
def overview(db: Session = Depends(get_db)):

    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

    today_logs = db.query(OperationLog).filter(
        OperationLog.created_at >= today
    ).count()

    today_failed = db.query(OperationLog).filter(
        OperationLog.created_at >= today,
        OperationLog.status == "failed",
    ).count()

    module_rows = (
        db.query(OperationLog.module, func.count(OperationLog.id))
        .group_by(OperationLog.module)
        .order_by(func.count(OperationLog.id).desc())
        .limit(6)
        .all()
    )

    action_rows = (
        db.query(OperationLog.action, func.count(OperationLog.id))
        .group_by(OperationLog.action)
        .order_by(func.count(OperationLog.id).desc())
        .limit(6)
        .all()
    )

    recent = (
        db.query(OperationLog)
        .order_by(OperationLog.id.desc())
        .limit(8)
        .all()
    )

    return {
        "users": db.query(User).count(),
        "admins": db.query(User).filter(User.role == "admin").count(),
        "teachers": db.query(User).filter(User.role == "teacher").count(),
        "disabled_users": db.query(User).filter(User.status == "disabled").count(),
        "students": db.query(Student).count(),
        "classes": db.query(Class).count(),
        "subjects": db.query(Subject).count(),
        "scores": db.query(Score).count(),
        "logs": db.query(OperationLog).count(),
        "today_logs": today_logs,
        "today_failed": today_failed,
        "modules": [{"name": name, "count": count} for name, count in module_rows],
        "actions": [{"name": name, "count": count} for name, count in action_rows],
        "recent": [
            {
                "id": row.id,
                "username": row.username or "",
                "real_name": row.real_name or "",
                "module": row.module,
                "action": row.action,
                "status": row.status,
                "created_at": row.created_at.isoformat() if row.created_at else None,
            }
            for row in recent
        ],
    }
