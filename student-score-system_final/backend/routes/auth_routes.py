# -*- coding: utf-8 -*-
"""
登录 / 退出 / 当前用户 / 验证码。

验证码是第一次作业的内容，搬进期末项目换成服务端出题：
  · 出题：GET /api/auth/captcha，返回一个随机四则运算的 SVG 图片
    和一个 captcha_id；
  · 校验：登录时把 captcha_id + 用户填的答案传回来，一次性使用，
    5 分钟过期。
服务端出题意味着答案不在前端代码里，比纯前端 mock 的验证码实在。
"""

import base64
import random
import secrets
import time

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel
from sqlalchemy.orm import Session

from audit import client_ip, write_log
from database import get_db
from models.user_model import User
from security import create_token, hash_password, verify_password


router = APIRouter(prefix="/api/auth", tags=["登录认证"])


# ============================================================
# 验证码
# ============================================================

# captcha_id -> {"answer": "12", "expires": 时间戳}
# 进程内存，重启即清空；课程项目单进程跑，够用。
_CAPTCHAS: dict[str, dict] = {}

CAPTCHA_TTL = 300


def _cleanup_captchas() -> None:
    now = time.time()

    for key in [k for k, v in _CAPTCHAS.items() if v["expires"] < now]:
        _CAPTCHAS.pop(key, None)


def _captcha_svg(question: str) -> str:
    """画一张带噪点的验证码图（SVG，不依赖 Pillow）。"""

    rnd = random.SystemRandom()

    width, height = 132, 44

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#fdfdfc"/>',
    ]

    # 噪点线
    for _ in range(4):
        x1, y1 = rnd.randint(0, width), rnd.randint(0, height)
        x2, y2 = rnd.randint(0, width), rnd.randint(0, height)
        parts.append(
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
            f'stroke="#aeb3ac" stroke-width="1"/>'
        )

    # 字符逐个轻微倾斜，避免整行都是同一个角度
    x = 14

    for char in question:
        angle = rnd.randint(-14, 14)
        y = rnd.randint(28, 34)
        parts.append(
            f'<text x="{x}" y="{y}" font-family="Consolas, monospace" '
            f'font-size="21" fill="#1b1f1c" '
            f'transform="rotate({angle} {x} {y})">{char}</text>'
        )
        x += 20

    parts.append("</svg>")

    return "".join(parts)


@router.get("/captcha")
def captcha():
    """出一道新题。答案只存在服务端。"""

    _cleanup_captchas()

    left = random.randint(2, 9)
    right = random.randint(2, 9)

    # 单运算符，保证口算一眼出答案
    operator = random.choice(["+", "-", "×"])

    if operator == "-" and right > left:
        left, right = right, left

    question = f"{left}{operator}{right}=?"

    if operator == "+":
        answer = left + right
    elif operator == "-":
        answer = left - right
    else:
        answer = left * right

    captcha_id = secrets.token_urlsafe(12)

    _CAPTCHAS[captcha_id] = {
        "answer": str(answer),
        "expires": time.time() + CAPTCHA_TTL,
    }

    svg = _captcha_svg(question)

    return {
        "captcha_id": captcha_id,
        "image": "data:image/svg+xml;base64,"
        + base64.b64encode(svg.encode("utf-8")).decode("ascii"),
        "expires_in": CAPTCHA_TTL,
    }


def _check_captcha(captcha_id: str, code: str) -> bool:
    """核对验证码。对错都作废，防止同一个码反复猜。"""

    if not captcha_id or not code:
        return False

    item = _CAPTCHAS.pop(captcha_id, None)

    if not item:
        return False

    if item["expires"] < time.time():
        return False

    return item["answer"].strip().lower() == str(code).strip().lower()


# ============================================================
# 登录 / 退出 / 当前用户
# ============================================================

class LoginBody(BaseModel):
    username: str = ""
    password: str = ""
    captcha_id: str = ""
    captcha_code: str = ""


class PasswordBody(BaseModel):
    old_password: str = ""
    new_password: str = ""


def _user_payload(user: User) -> dict:
    return {
        "id": user.id,
        "username": user.username,
        "real_name": user.real_name,
        "role": user.role,
        "status": user.status,
        "phone": user.phone,
        "email": user.email,
        "last_login_at": user.last_login_at.isoformat() if user.last_login_at else None,
    }


@router.post("/login")
def login(body: LoginBody, request: Request, db: Session = Depends(get_db)):

    username = (body.username or "").strip()

    captcha_ok = _check_captcha(body.captcha_id, body.captcha_code)

    ip = client_ip(request)

    if not captcha_ok:

        write_log(
            username=username,
            module="登录认证",
            action="登录失败",
            detail="验证码不正确或已过期",
            status="failed",
            ip=ip,
            user_agent=request.headers.get("user-agent", ""),
        )

        return {
            "success": False,
            "message": "验证码不正确或已过期，请点图片换一张。",
        }

    if not username or not body.password:

        return {
            "success": False,
            "message": "请输入用户名和密码。",
        }

    user = db.query(User).filter(User.username == username).first()

    if not user or not verify_password(body.password, user.password_hash):

        write_log(
            username=username,
            module="登录认证",
            action="登录失败",
            detail="用户名或密码错误",
            status="failed",
            ip=ip,
            user_agent=request.headers.get("user-agent", ""),
        )

        return {
            "success": False,
            "message": "用户名或密码错误。",
        }

    if user.status != "active":

        write_log(
            username=username,
            real_name=user.real_name or "",
            role=user.role,
            module="登录认证",
            action="登录失败",
            detail="账号已停用",
            status="failed",
            ip=ip,
            user_agent=request.headers.get("user-agent", ""),
        )

        return {
            "success": False,
            "message": "该账号已被停用，请联系管理员。",
        }

    from datetime import datetime

    user.last_login_at = datetime.now()
    db.commit()

    token = create_token(
        user_id=user.id,
        username=user.username,
        role=user.role,
        real_name=user.real_name or "",
    )

    write_log(
        username=user.username,
        real_name=user.real_name or "",
        role=user.role,
        module="登录认证",
        action="登录",
        detail="登录成功",
        status="success",
        ip=ip,
        user_agent=request.headers.get("user-agent", ""),
    )

    return {
        "success": True,
        "message": "登录成功",
        "token": token,
        "user": _user_payload(user),
    }


@router.get("/me")
def me(request: Request, db: Session = Depends(get_db)):

    info = getattr(request.state, "user", None) or {}

    user = (
        db.query(User)
        .filter(User.id == int(info.get("uid") or 0))
        .first()
    )

    if not user:
        return {"success": False, "message": "账号不存在。"}

    return {"success": True, "user": _user_payload(user)}


@router.post("/logout")
def logout(request: Request, db: Session = Depends(get_db)):

    info = getattr(request.state, "user", None) or {}

    user = None

    if info.get("uid"):
        user = db.query(User).filter(User.id == int(info["uid"])).first()

    write_log(
        username=(user.username if user else info.get("username", "")),
        real_name=(user.real_name if user else info.get("real_name", "")),
        role=(user.role if user else info.get("role", "")),
        module="登录认证",
        action="退出登录",
        detail="用户主动退出",
        status="success",
        ip=client_ip(request),
        user_agent=request.headers.get("user-agent", ""),
    )

    return {"success": True, "message": "已退出登录"}


@router.post("/password")
def change_password(
    body: PasswordBody,
    request: Request,
    db: Session = Depends(get_db),
):

    info = getattr(request.state, "user", None) or {}

    user = db.query(User).filter(User.id == int(info.get("uid") or 0)).first()

    if not user:
        return {"success": False, "message": "账号不存在。"}

    if not verify_password(body.old_password, user.password_hash):
        return {"success": False, "message": "原密码不正确。"}

    if len(body.new_password or "") < 6:
        return {"success": False, "message": "新密码至少 6 位。"}

    user.password_hash = hash_password(body.new_password)
    db.commit()

    write_log(
        username=user.username,
        real_name=user.real_name or "",
        role=user.role,
        module="登录认证",
        action="修改密码",
        status="success",
        ip=client_ip(request),
    )

    return {"success": True, "message": "密码已修改，请重新登录。"}
