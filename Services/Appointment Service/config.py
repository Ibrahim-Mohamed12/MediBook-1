import os

# ===== Team parameters (brief, section 3) =====
TEAM_NUMBER = 1                     
CLINIC_NAME = "MediBook-{}".format(TEAM_NUMBER)

# ===== Service =====
SERVICE_NAME = "appointment"
SERVICE_PORT = 5001
DEBUG = True

# ===== Database (MySQL 8, database clinic_system) =====
DB_CONFIG = {
    "host":     os.getenv("DB_HOST",     "127.0.0.1"),
    "port":     int(os.getenv("DB_PORT", "3306")),
    "user":     os.getenv("DB_USER",     "clinic_user"),
    "password": os.getenv("DB_PASSWORD", "User2005"),
    "database": os.getenv("DB_NAME",     "clinic_system"),
    "autocommit": False,
}


# ===== Dependent service URLs =====
BILLING_SERVICE_URL     = os.getenv("BILLING_SERVICE_URL",     "http://127.0.0.1:5003")
NOTIFICATION_SERVICE_URL = os.getenv("NOTIFICATION_SERVICE_URL", "http://127.0.0.1:5005")
PATIENT_SERVICE_URL     = os.getenv("PATIENT_SERVICE_URL",     "http://127.0.0.1:5004")
DOCTOR_SERVICE_URL      = os.getenv("DOCTOR_SERVICE_URL",      "http://127.0.0.1:5002")


REQUEST_TIMEOUT = 3