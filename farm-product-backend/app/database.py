import os
import logging
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, DeclarativeBase

# Load .env file from project root or backend directory
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

logger = logging.getLogger("village_fresh.database")
logging.basicConfig(level=logging.INFO)

DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "Admin%40123")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "farm_delivery")
USE_SQLITE_FALLBACK = os.getenv("USE_SQLITE_FALLBACK", "true").lower() in ("true", "1", "yes")

mysql_url = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}?ssl_verify_cert=false"

# Try connecting to MySQL; if unreachable and fallback enabled, switch to SQLite
engine = None
try:
    test_engine = create_engine(mysql_url, connect_args={"connect_timeout": 2})
    with test_engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    engine = test_engine
    logger.info("Successfully connected to MySQL database: %s", DB_NAME)
except Exception as e:
    if USE_SQLITE_FALLBACK:
        sqlite_file = Path(__file__).resolve().parent.parent / "farm_delivery.db"
        sqlite_file.parent.mkdir(parents=True, exist_ok=True)
        sqlite_url = f"sqlite:///{sqlite_file.resolve().as_posix()}"
        logger.warning(
            "MySQL connection to %s:%s failed (%s). Falling back to local SQLite database: %s",
            DB_HOST, DB_PORT, str(e), sqlite_url
        )
        engine = create_engine(sqlite_url, connect_args={"check_same_thread": False})
    else:
        logger.error("Failed to connect to MySQL database: %s", e)
        raise e

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class Base(DeclarativeBase):
    pass

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
