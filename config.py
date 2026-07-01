from pathlib import Path
import os

from dotenv import load_dotenv


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / ".env")

MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017").strip() or "mongodb://localhost:27017"
DB_NAME = os.getenv("DB_NAME", "shubh_garhi").strip() or "shubh_garhi"
CORS_ORIGINS = [origin.strip() for origin in os.getenv("CORS_ORIGINS", "*").split(",") if origin.strip()]
