from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from sqlalchemy import text

import database
from database import engine
from middleware import register as register_auth_middleware
from routes.admin_routes import router as admin_router
from routes.auth_routes import router as auth_router
from routes.class_routes import router as class_router
from routes.student_routes import router as student_router
from routes.subject_routes import router as subject_router
from routes.score_routes import router as score_router
from routes.statistics_routes import router as statistics_router
from routes.warning_routes import router as warning_router


# 前端构建产物（npm run build 生成）。
# 有它就能只启动这一个服务，浏览器直接访问 8000 端口。
DIST_DIR = Path(__file__).resolve().parent.parent / "frontend" / "dist"


app = FastAPI(
    title="学生成绩多维分析系统",
    description="学生 / 班级 / 科目维护、成绩录入与多维分析。",
)


app.add_middleware(
    CORSMiddleware,
    # 开发模式（前端跑在 5173）需要跨域；
    # 生产模式前端由本服务托管，是同源，不走 CORS。
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 认证 + 操作日志。
# 必须在 CORS 之后注册：这样它是外层，OPTIONS 预检先被放过，
# 真正的 /api 请求进来才做令牌校验。
register_auth_middleware(app)


@app.get("/api/health")
def health():
    """健康检查：确认服务活着、数据库能连上。"""
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "success": True,
            "message": "后端服务正常，数据库连接成功。",
            "database": (
                "sqlite" if database.IS_SQLITE else "mysql"
            ),
        }

    except Exception as e:
        return {
            "success": False,
            "message": "数据库连接失败",
            "error": str(e),
        }


@app.get("/api/test-db")
def test_database():
    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            value = result.scalar()

        return {
            "success": True,
            "message": "数据库连接成功！",
            "result": value
        }

    except Exception as e:
        return {
            "success": False,
            "message": "数据库连接失败",
            "error": str(e)
        }


# 注册班级、学生、科目路由
app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(class_router)
app.include_router(student_router)
app.include_router(subject_router)
app.include_router(score_router)
app.include_router(statistics_router)
app.include_router(warning_router)


# ============================================================
# 前端页面
# ------------------------------------------------------------
# 这一段必须放在所有 /api 路由之后：
# FastAPI 按注册顺序匹配，/api/... 会先命中上面的路由。
# ============================================================

if DIST_DIR.is_dir():

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_frontend(full_path: str):
        """托管前端。

        命中真实文件（assets/*.js、favicon.svg…）就返回文件，
        其它路径一律回 index.html —— 前端用的是 history 路由，
        直接刷新 /classes、/scores 这类深链接也要能打开。
        """

        if full_path:

            candidate = (DIST_DIR / full_path).resolve()

            # 防目录穿越：只允许 dist 里面的文件
            if candidate.is_file() and DIST_DIR in candidate.parents:
                return FileResponse(candidate)

        return FileResponse(DIST_DIR / "index.html")

else:

    @app.get("/", include_in_schema=False)
    def no_dist():
        return HTMLResponse(
            """
            <meta charset="utf-8">
            <body style="font-family:system-ui;padding:40px;line-height:1.8">
              <h2>后端已启动，但前端还没有构建</h2>
              <p>请在 <code>frontend</code> 目录执行 <code>npm run build</code>，
                 或者用 <code>run_gui.bat --dev</code> 以开发模式启动。</p>
              <p>接口文档：<a href="/docs">/docs</a></p>
            </body>
            """,
            status_code=200,
        )
