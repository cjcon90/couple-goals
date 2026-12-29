from app import config, db

db.create(config.DB_PATH)
print(f"Created {config.DB_PATH}")
