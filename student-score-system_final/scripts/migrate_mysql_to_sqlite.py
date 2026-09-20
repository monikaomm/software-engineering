# -*- coding: utf-8 -*-
"""
把 MySQL 里的数据搬到项目内的 SQLite 文件（一次性迁移）。

用途：项目原本用 MySQL，数据存在数据库服务器上、不在项目里。
切到 SQLite 后数据就是 backend/data/*.db 这个文件，
可以跟着项目一起拷贝 / 提交到 Gitee。

前置：.env 里 DB_ENGINE=sqlite，且原来的 MySQL 连接信息（DB_HOST 等）还在。

用法：
    backend\\venv\\Scripts\\python.exe scripts\\migrate_mysql_to_sqlite.py

会先清空 SQLite 里的 5 张表再导入，可重复执行。
不会改动 MySQL，也不会删库。
"""

import os
import sys
from decimal import Decimal
from pathlib import Path

BACKEND = Path(__file__).resolve().parent.parent / "backend"
os.chdir(BACKEND)
sys.path.insert(0, str(BACKEND))

try:
    # 跟随控制台编码（中文 Windows 是 GBK），别强行改 UTF-8
    sys.stdout.reconfigure(errors="replace")
except Exception:
    pass

from dotenv import load_dotenv  # noqa: E402
from sqlalchemy import create_engine, insert, select, text  # noqa: E402

load_dotenv(BACKEND / ".env")

import database  # noqa: E402
from database import Base, engine as target_engine  # noqa: E402
from models.class_model import Class  # noqa: E402
from models.score_model import Score  # noqa: E402
from models.score_warning_model import ScoreWarning  # noqa: E402
from models.student_model import Student  # noqa: E402
from models.subject_model import Subject  # noqa: E402


DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "student_score_system")

SOURCE_URL = (
    f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}"
    f"@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4"
)

# 按外键依赖顺序：先字典表，再业务表
TABLES = [Class, Subject, Student, Score, ScoreWarning]


def clean(value):
    """Decimal 在 SQLite 上按 float 存，这里显式转一下，避免驱动适配问题"""
    if isinstance(value, Decimal):
        return float(value)
    return value


def main():

    if not database.IS_SQLITE:
        print("当前 .env 的 DB_ENGINE 不是 sqlite。")
        print("请先在 backend\\.env 里写 DB_ENGINE=sqlite 再执行本脚本。")
        return 1

    print("=" * 68)
    print("MySQL  ->  SQLite 数据迁移")
    print("=" * 68)
    print(f"  来源：{DB_USER}@{DB_HOST}:{DB_PORT}/{DB_NAME}")
    print(f"  目标：{database.DATABASE_URL}")
    print()

    try:
        source_engine = create_engine(SOURCE_URL)

        with source_engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception as error:
        print(f"  连不上 MySQL：{error}")
        return 1

    # 目标表建出来
    Base.metadata.create_all(bind=target_engine)

    counts = {}

    try:
        with source_engine.connect() as src, target_engine.begin() as dst:

            # 先清空目标（反序删，避免外键顺序问题）
            for model in reversed(TABLES):
                dst.execute(text(f"DELETE FROM `{model.__tablename__}`"))

            # 再按顺序导
            for model in TABLES:
                table = model.__tablename__

                rows = [
                    {
                        key: clean(value)
                        for key, value in dict(row).items()
                    }
                    for row in src.execute(
                        select(model.__table__)
                    ).mappings()
                ]

                if rows:
                    dst.execute(insert(model.__table__), rows)

                counts[table] = len(rows)
                print(f"  导入 {table:<16} {len(rows)} 行")

    except Exception as error:
        print()
        print(f"  迁移失败：{error}")
        return 1

    print()
    print("  校验（读回来再数一遍）：")

    ok = True

    with target_engine.connect() as conn:
        for table, expected in counts.items():
            actual = conn.execute(
                text(f"SELECT COUNT(*) FROM `{table}`")
            ).scalar()

            flag = "OK" if actual == expected else "!! 不一致"
            if actual != expected:
                ok = False

            print(f"    {table:<16} {actual} 行  {flag}")

    if not ok:
        print()
        print("  行数对不上，请检查。")
        return 1

    print()
    print("  迁移完成。数据现在就在项目里：")
    print(f"    {database.DEFAULT_SQLITE_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
