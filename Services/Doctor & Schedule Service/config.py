import os

# ===== Team parameters (brief, section 3) =====
TEAM_NUMBER = 7                        # <-- put your team number T here
CLINIC_NAME = "MediBook-{}".format(TEAM_NUMBER)

# ===== Service =====
SERVICE_NAME = "doctor & schedule"
SERVICE_PORT = 5002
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
