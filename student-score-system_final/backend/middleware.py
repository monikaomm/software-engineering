# -*- coding: utf-8 -*-
"""
请求闸门：先认证，再让请求过去，出来时补一条操作日志。

为什么用中间件而不是给每个路由挂依赖：

  · 现有 6 个业务路由文件（班级 / 学生 / 科目 / 成绩 / 统计 / 预警）
    一共几十个接口，逐个加 Depends 既啰嗦又容易漏；
  · 「所有 /api 都要登录」是一条全局规则，写在全局最不容易忘；
  · 操作日志也正好在同一层做 —— 谁、哪个接口、成没成功、
    耗时多少，响应回来的时候全都知道了。

放行的只有：登录、验证码、健康检查、接口文档。
"""

import time

from fastapi import Request
from fastapi.responses import JSONResponse

from audit import action_of, client_ip, module_of, write_log
from security import bearer_token, parse_token


# 不需要登录就能访问的接口
PUBLIC_PATHS = {
    "/api/auth/login",
    "/api/auth/captcha",
    "/api/auth/logout",   # 令牌过期也要允许退出，前端清本地状态即可
    "/api/health",
    "/api/test-db",
}

# 这些前缀只有管理员能进
ADMIN_PREFIX = "/api/admin"

# 需要记日志的方法（读接口只记登录，不然日志表会被 GET 刷满）
LOGGED_POST_PATHS = {
    "/api/admin/logs/clear",
}

# 登录和退出由路由自己写日志（要区分「登录失败」），
# 中间件跳过，否则同一件事会记两条。
AUDIT_SKIP_PATHS = {
    "/api/auth/login",
    "/api/auth/logout",
}

# 个别接口的动作名比「新增/修改」更具体
SPECIAL_ACTIONS = {
    "/api/auth/password": "修改密码",
    "/api/admin/logs/clear": "清空日志",
}

WRITE_METHODS = {"POST", "PUT", "PATCH", "DELETE"}


def _unauthorized(message: str) -> JSONResponse:
    return JSONResponse(
        status_code=401,
        content={"success": False, "message": message, "code": "unauthorized"},
    )


def _forbidden(message: str) -> JSONResponse:
    return JSONResponse(
        status_code=403,
        content={"success": False, "message": message, "code": "forbidden"},
    )


def register(app) -> None:

    @app.middleware("http")
    async def auth_and_audit(request: Request, call_next):

        # 跨域预检不带令牌，直接放过
        if request.method.upper() == "OPTIONS":
            return await call_next(request)

        path = request.url.path
        user = None

        if path.startswith("/api/"):

            token = bearer_token(request.headers.get("authorization"))
            payload = parse_token(token) if token else None

            if payload:
                user = payload
                request.state.user = payload

            if path not in PUBLIC_PATHS:

                if not payload:
                    return _unauthorized("登录状态已失效，请重新登录。")

                if path.startswith(ADMIN_PREFIX) and payload.get("role") != "admin":
                    return _forbidden("只有管理员可以访问该功能。")

        started = time.perf_counter()

        response = await call_next(request)

        duration_ms = int((time.perf_counter() - started) * 1000)

        # ---------- 操作日志 ----------
        should_log = (
            path.startswith("/api/")
            and path not in AUDIT_SKIP_PATHS
            and (
                request.method.upper() in WRITE_METHODS
                or path in LOGGED_POST_PATHS
            )
        )

        if should_log:

            info = user or {}

            write_log(
                username=info.get("username", ""),
                real_name=info.get("real_name", ""),
                role=info.get("role", ""),
                module=module_of(path),
                action=SPECIAL_ACTIONS.get(path) or action_of(request.method),
                target=_target_of(path),
                detail=_detail_of(request),
                status="success" if response.status_code < 400 else "failed",
                ip=client_ip(request),
                user_agent=request.headers.get("user-agent", ""),
                duration_ms=duration_ms,
            )

        return response


def _target_of(path: str) -> str:
    """把 /api/students/12 之类的路径变成「12」这种操作对象。"""

    parts = [p for p in path.split("/") if p]

    if len(parts) >= 3 and parts[-1].isdigit():
        return f"#{parts[-1]}"

    return ""


def _detail_of(request: Request) -> str:
    query = request.url.query

    text = f"{request.method.upper()} {request.url.path}"

    if query:
        text += f"?{query}"

    return text
