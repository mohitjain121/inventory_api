import logging
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

# --- 1. Configure Logging ---
logger = logging.getLogger(__name__)

load_dotenv()

# --- 2. Load Database URL ---
SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL")

# Log warning if URL is missing (Common setup error)
if not SQLALCHEMY_DATABASE_URL:
    logger.error("DATABASE_URL not found in .env file! Application will fail.")

# --- 3. Determine Connection Arguments ---
# SQLite needs specific args, Postgres does not.
if SQLALCHEMY_DATABASE_URL and SQLALCHEMY_DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}
    logger.info("Database mode: SQLite")
else:
    connect_args = {}
    logger.info("Database mode: Production (Postgres/Other)")

# --- 4. Create The Engine ---
logger.info("Initializing Database Connection...")

try:
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL, 
        connect_args=connect_args  # FIX: Use the variable we defined above
    )
    logger.info("Database Engine created successfully.")
except Exception as e:
    logger.error(f"Failed to create Database Engine: {e}")
    raise e

# --- 5. The SessionLocal & Base ---
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()