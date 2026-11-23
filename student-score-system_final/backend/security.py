# -*- coding: utf-8 -*-
"""
密码摘要与登录令牌。

这里刻意不引第三方库（PyJWT、passlib、bcrypt）：

  · 需要的能力只有两个 ——「把密码存成不可逆的摘要」和
    「签发一个带有效期的令牌」，标准库的 hashlib + hmac 就够；
  · 多一个依赖就多一个装不上的可能（bcrypt 在部分 Windows + 新 Python
    上没有现成 wheel，会现场编译），而这个项目要求「克隆下来双击就能跑」。

摘要用 PBKDF2-HMAC-SHA256，每个密码单独随机盐；
令牌用 HMAC-SHA256 自己签，格式：

    v1.<base64url(payload)>.<base64url(signature)>

payload 里带 uid / username / role / exp，服务端不存会话，
所以「退出登录」在前端清掉令牌即可，服务端只补一条操作日志。
"""

import base64
import hashlib
import hmac
import json
import os
import secrets
import time

# 签名密钥：正式部署时在 backend/.env 里设 AUTH_SECRET。
# 没设就用一个固定串 —— 本地课程演示够用，但令牌可以被伪造，
# 所以这里留了明确的提示。
SECRET_KEY = os.getenv("AUTH_SECRET", "").strip()

if not SECRET_KEY:
    SECRET_KEY = "student-score-system-local-dev-secret"
    SECRET_KEY_IS_DEFAULT = True
else:
    SECRET_KEY_IS_DEFAULT = False

# 令牌有效期（秒），默认 12 小时
TOKEN_TTL = int(os.getenv("AUTH_TOKEN_TTL", str(12 * 60 * 60)))

# PBKDF2 迭代次数：20 万次在普通笔记本上约 60~100ms，
# 登录一次感觉不到，暴力破解的成本却高得多。
PBKDF2_ROUNDS = 200_000

TOKEN_PREFIX = "v1"


# ============================================================
# 密码
# ============================================================

def hash_password(password: str) -> str:
    """把明文密码变成可以入库的字符串。

    格式：pbkdf2_sha256$迭代次数$盐$摘要
    盐和迭代次数一起存进去，以后想调次数也能兼容旧数据。
    """

    if not isinstance(password, str) or not password:
        raise ValueError("密码不能为空")

    salt = secrets.token_bytes(16)

    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PBKDF2_ROUNDS,
    )

    return "pbkdf2_sha256${}${}${}".format(
        PBKDF2_ROUNDS,
        salt.hex(),
        digest.hex(),
    )


def verify_password(password: str, stored: str) -> bool:
    """校验明文密码与库里的摘要是否匹配。"""

    if not password or not stored:
        return False

    try:
        algorithm, rounds, salt_hex, digest_hex = stored.split("$")

    except ValueError:
        return False

    if algorithm != "pbkdf2_sha256":
        return False

    try:
        rounds = int(rounds)
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(digest_hex)

    except ValueError:
        return False

    actual = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        rounds,
    )

    # 定长比较，避免根据耗时猜密码
    return hmac.compare_digest(actual, expected)


# ============================================================
# 令牌
# ============================================================

def _b64encode(raw: bytes) -> str:
    """base64url 编码，去掉补齐的等号（放进请求头更干净）。"""

    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def _b64decode(text: str) -> bytes:
    padding = "=" * (-len(text) % 4)

    return base64.urlsafe_b64decode(text + padding)


def _sign(message: bytes) -> bytes:
    return hmac.new(
        SECRET_KEY.encode("utf-8"),
        message,
        hashlib.sha256,
    ).digest()


def create_token(user_id: int, username: str, role: str, real_name: str = "") -> str:
    """签发访问令牌。"""

    payload = {
        "uid": user_id,
        "username": username,
        "role": role,
        "real_name": real_name,
        "exp": int(time.time()) + TOKEN_TTL,
    }

    body = _b64encode(
        json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    )

    message = f"{TOKEN_PREFIX}.{body}".encode("ascii")

    return f"{TOKEN_PREFIX}.{body}.{_b64encode(_sign(message))}"


def parse_token(token: str) -> dict | None:
    """校验令牌，返回 payload；任何一处不对都返回 None。"""

    if not token or not isinstance(token, str):
        return None

    parts = token.split(".")

    if len(parts) != 3 or parts[0] != TOKEN_PREFIX:
        return None

    prefix, body, signature = parts

    message = f"{prefix}.{body}".encode("ascii")

    try:
        expected = _sign(message)
        actual = _b64decode(signature)
    except Exception:
        return None

    if not hmac.compare_digest(actual, expected):
        return None

    try:
        payload = json.loads(_b64decode(body).decode("utf-8"))

    except Exception:
        return None

    if not isinstance(payload, dict):
        return None

    if int(payload.get("exp") or 0) < int(time.time()):
        return None

    return payload


def bearer_token(authorization: str | None) -> str:
    """从 Authorization 头里取出令牌本体。"""

    if not authorization:
        return ""

    value = authorization.strip()

    if value.lower().startswith("bearer "):
        return value[7:].strip()

    return value
