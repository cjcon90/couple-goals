import os

DB_PATH = os.environ.get("DB_PATH", "data/plan.db")
SECRET_KEY = os.environ.get("SECRET_KEY", "")
SITE_URL = os.environ.get("SITE_URL", "http://localhost:8000").rstrip("/")
