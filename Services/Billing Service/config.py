import os

TEAM_NUMBER = 1
SERVICE_NAME = "billing"
SERVICE_PORT = 5003

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "clinic_user"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "clinic_system"),
    "connection_timeout": 3,
}
