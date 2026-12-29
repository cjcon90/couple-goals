import os

DB_PATH = os.environ.get("DB_PATH", "data/plan.db")
SECRET_KEY = os.environ.get("SECRET_KEY", "")
SETUP_CODE = os.environ.get("SETUP_CODE", "")
SITE_URL = os.environ.get("SITE_URL", "http://localhost:8000").rstrip("/")
