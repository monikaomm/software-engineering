"""
数据库连接。

支持两种后端，靠 backend/.env 里的 DB_ENGINE 切换：

  DB_ENGINE=sqlite    （默认）
      数据就是项目里的一个文件：backend/data/student_score_system.db
      不用装 MySQL、不用配账号密码，克隆下来就能跑。

  DB_ENGINE=mysql
      用 MySQL，连接信息读 DB_HOST / DB_PORT / DB_USER / DB_PASSWORD / DB_NAME。

默认走 SQLite：把整个项目拷给别人（或推到 Gitee）时，数据跟着代码一起走。
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

BACKEND_DIR = Path(__file__).resolve().parent

# 读取 .env 文件
load_dotenv(BACKEND_DIR / ".env")

# 数据库类型：sqlite（默认）或 mysql
DB_ENGINE = os.getenv("DB_ENGINE", "sqlite").strip().lower()

# SQLite 数据文件位置（可以改 DB_PATH，默认在 backend/data/ 下）
DEFAULT_SQLITE_PATH = BACKEND_DIR / "data" / "student_score_system.db"

# 是否把每条 SQL 都打印到控制台。
# 默认关闭：一多起来光是往终端写字就会明显拖慢接口响应，
# 需要排查 SQL 时在 .env 里加一行 DB_ECHO=true 就能打开。
DB_ECHO = os.getenv(
    "DB_ECHO",
    "false"
).strip().lower() in ("1", "true", "yes", "on")


def build_database_url():
    """按 DB_ENGINE 拼出连接串"""

    if DB_ENGINE == "mysql":

        db_host = os.getenv("DB_HOST", "localhost")
        db_port = os.getenv("DB_PORT", "3306")
        db_user = os.getenv("DB_USER", "root")
        db_password = os.getenv("DB_PASSWORD", "")
        db_name = os.getenv("DB_NAME", "student_score_system")

        return (
            f"mysql+pymysql://{db_user}:{db_password}"
            f"@{db_host}:{db_port}/{db_name}?charset=utf8mb4"
        )

    # 默认 SQLite：数据文件落在项目里
    db_path = os.getenv("DB_PATH")

    if db_path:
        sqlite_file = Path(db_path)
        if not sqlite_file.is_absolute():
            sqlite_file = BACKEND_DIR / sqlite_file
    else:
        sqlite_file = DEFAULT_SQLITE_PATH

    # 目录不存在就先建出来（sqlite 不会自己建目录）
    sqlite_file.parent.mkdir(parents=True, exist_ok=True)

    # Windows 路径里的反斜杠在连接串里要用正斜杠
    return f"sqlite:///{sqlite_file.as_posix()}"


DATABASE_URL = build_database_url()

IS_SQLITE = DATABASE_URL.startswith("sqlite")

# SQLite 相关参数：
#   check_same_thread=False —— FastAPI 的同步接口跑在线程池里，
#   连接会在不同线程间用，SQLite 默认不允许，这里放开。
engine_kwargs = {"echo": DB_ECHO}

if IS_SQLITE:
    engine_kwargs["connect_args"] = {"check_same_thread": False}

# 创建数据库引擎
engine = create_engine(DATABASE_URL, **engine_kwargs)

# 创建数据库会话
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# ORM 基类
Base = declarative_base()


# 获取数据库连接
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
