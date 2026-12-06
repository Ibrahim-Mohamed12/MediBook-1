import os
from decimal import Decimal

TEAM_NUMBER = 1
SERVICE_NAME = "billing"
SERVICE_PORT = 5003
BOOKING_FEE = Decimal(20 + TEAM_NUMBER)
LOYALTY_THRESHOLD = 3 + TEAM_NUMBER % 3
LOYALTY_RATE = Decimal("0.10")

DEBUG = True

DOCTOR_SERVICE_URL = os.getenv("DOCTOR_SERVICE_URL", "http://127.0.0.1:5002").rstrip("/")
PATIENT_SERVICE_URL = os.getenv("PATIENT_SERVICE_URL", "http://127.0.0.1:5004").rstrip("/")

# ===== Database (MySQL 8, database clinic_system) =====
DB_CONFIG = {
    "host":     os.getenv("DB_HOST",     "127.0.0.1"),
    "port":     int(os.getenv("DB_PORT", "3306")),
    "user":     os.getenv("DB_USER",     "clinic_user"),
    "password": os.getenv("DB_PASSWORD", "User2005"),
    "database": os.getenv("DB_NAME",     "clinic_system"),
    "autocommit": False,
}
