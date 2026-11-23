# -*- coding: utf-8 -*-
"""
数据库自检 / 初始化。

按 backend/.env 里的 DB_ENGINE 分两种方式：

  sqlite（默认）
      数据文件在 backend/data/student_score_system.db；
      文件/目录不存在会自动创建，然后建缺失的表。

  mysql
      先按 DB_USER / DB_PASSWORD 连服务器，库不存在就 CREATE DATABASE，
      再建缺失的表。

两种情况都只补缺失的东西，不会删表、不会改已有数据，可以反复执行。

用法：
    backend\\venv\\Scripts\\python.exe backend\\init_db.py

run_gui.bat 启动前会自动跑一次；连不上数据库时会给出明确提示并终止。
"""

import os
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parent
os.chdir(BACKEND)
sys.path.insert(0, str(BACKEND))

try:
    # 跟随控制台编码（中文 Windows 是 GBK）：
    # 不要强行改成 UTF-8 —— 启动脚本不做 chcp，
    # 强改会让中文在普通 cmd 窗口里变成乱码。
    # 这里只保证个别打不出来的字符不至于让脚本崩掉。
    sys.stdout.reconfigure(errors="replace")
except Exception:
    pass

from sqlalchemy import create_engine, text  # noqa: E402

from database import (  # noqa: E402
    BACKEND_DIR,
    DB_ENGINE,
    DATABASE_URL,
    IS_SQLITE,
    engine,
)


def fail(message, error=None):
    print()
    print(f"[数据库] {message}")
    if error is not None:
        print(f"         详情：{error}")
    sys.exit(1)


print("数据库自检 ...")
print(f"  类型：{DB_ENGINE}")

if IS_SQLITE:
    from database import DEFAULT_SQLITE_PATH

    sqlite_file = Path(
        os.getenv("DB_PATH") or DEFAULT_SQLITE_PATH
    )

    if not sqlite_file.is_absolute():
        sqlite_file = BACKEND_DIR / sqlite_file

    existed = sqlite_file.exists()

    print(f"  数据文件：{sqlite_file}")
    print(f"  {'已存在' if existed else '不存在，将新建'}")

    try:
        sqlite_file.parent.mkdir(parents=True, exist_ok=True)
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception as error:
        fail("打开 SQLite 数据文件失败（目录可能没有写权限）。", error)

else:

    from dotenv import load_dotenv

    load_dotenv(BACKEND / ".env")

    db_host = os.getenv("DB_HOST", "localhost")
    db_port = os.getenv("DB_PORT", "3306")
    db_user = os.getenv("DB_USER", "root")
    db_password = os.getenv("DB_PASSWORD", "")
    db_name = os.getenv("DB_NAME", "student_score_system")

    print(f"  目标：{db_user}@{db_host}:{db_port}/{db_name}")

    server_url = (
        f"mysql+pymysql://{db_user}:{db_password}"
        f"@{db_host}:{db_port}/?charset=utf8mb4"
    )

    try:
        server_engine = create_engine(server_url)
        with server_engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception as error:
        fail(
            "连不上 MySQL。请确认 MySQL 服务已启动，"
            "并且 backend\\.env 里的 DB_HOST / DB_PORT / DB_USER / DB_PASSWORD 正确。"
            "（如果把 DB_ENGINE 设成 sqlite，就完全不需要 MySQL。）",
            error,
        )

    try:
        with server_engine.connect() as conn:
            conn.execute(
                text(
                    f"CREATE DATABASE IF NOT EXISTS `{db_name}` "
                    f"CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
                )
            )
            conn.commit()
    except Exception as error:
        fail(f"创建数据库 `{db_name}` 失败（账号可能没有建库权限）。", error)

    server_engine.dispose()


# ---------- 建缺失的表 ----------
from database import Base  # noqa: E402
from models.class_model import Class  # noqa: E402,F401
from models.operation_log_model import OperationLog  # noqa: E402,F401
from models.score_model import Score  # noqa: E402,F401
from models.score_warning_model import ScoreWarning  # noqa: E402,F401
from models.student_model import Student  # noqa: E402,F401
from models.subject_model import Subject  # noqa: E402,F401
from models.user_model import User  # noqa: E402,F401

try:
    with engine.connect() as conn:
        if IS_SQLITE:
            before = {
                row[0]
                for row in conn.execute(
                    text("SELECT name FROM sqlite_master WHERE type='table'")
                ).all()
            }
        else:
            before = {
                row[0]
                for row in conn.execute(text("SHOW TABLES")).all()
            }

    Base.metadata.create_all(bind=engine)

    with engine.connect() as conn:
        if IS_SQLITE:
            after = {
                row[0]
                for row in conn.execute(
                    text("SELECT name FROM sqlite_master WHERE type='table'")
                ).all()
            }
        else:
            after = {
                row[0]
                for row in conn.execute(text("SHOW TABLES")).all()
            }
except Exception as error:
    fail("建表失败。", error)

created = sorted(after - before)

print(f"  已有表：{'、'.join(sorted(before)) or '（无）'}")

if created:
    print(f"  新建表：{'、'.join(created)}")
else:
    print("  表结构完整，无需新建。")


# ---------- 报一下各表行数，方便确认数据在不在 ----------
try:
    with engine.connect() as conn:
        counts = {
            table: conn.execute(
                text(f"SELECT COUNT(*) FROM `{table}`")
            ).scalar()
            for table in ("class", "student", "subject", "score", "score_warning")
        }

    print("  数据量：" + "，".join(f"{k}={v}" for k, v in counts.items()))
    print(f"  连接串：{DATABASE_URL if IS_SQLITE else '（MySQL，见 .env）'}")

    if counts["student"] == 0:
        print()
        print("  提示：现在还没有学生数据。可以跑一次示例数据脚本：")
        print("        scripts\\seed_gaosan.py --yes")
except Exception:
    pass


# ---------- 默认登录账号 ----------
# 第一次跑（表是空的）才写入，之后不管你改过什么密码都不会被覆盖。
from database import SessionLocal  # noqa: E402
from security import hash_password  # noqa: E402

DEFAULT_ACCOUNTS = [
    ("admin", "admin123", "系统管理员", "admin"),
    ("teacher", "teacher123", "王老师", "teacher"),
]

try:
    session = SessionLocal()

    try:
        existing = session.query(User).count()

        if existing == 0:
            session.add_all(
                [
                    User(
                        username=username,
                        password_hash=hash_password(password),
                        real_name=real_name,
                        role=role,
                        status="active",
                        remark="初始化时创建的默认账号",
                    )
                    for username, password, real_name, role in DEFAULT_ACCOUNTS
                ]
            )
            session.commit()

            print()
            print("  已创建默认登录账号（首次运行）：")
            for username, password, real_name, role in DEFAULT_ACCOUNTS:
                print(f"    {username} / {password}    （{real_name}，{role}）")
            print("  登录后可以在「用户管理」里改密码或新增账号。")

        else:
            print(f"  登录账号：已有 {existing} 个，未改动。")

    finally:
        session.close()

except Exception as error:
    print(f"  账号初始化跳过：{error}")


print("数据库就绪。")
