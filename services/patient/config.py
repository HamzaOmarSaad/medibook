"""Patient service settings."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from team_config import TEAM_NUMBER

SERVICE_NAME = "patient"
PORT = 5004
DB_CONFIG = {
    "host": os.environ.get("CLINIC_DB_HOST", "localhost"),
    "port": int(os.environ.get("CLINIC_DB_PORT", "3306")),
    "user": os.environ.get("CLINIC_DB_USER", "clinic_user"),
    "password": os.environ.get("CLINIC_DB_PASSWORD", ""),
    "database": "clinic_system",
}
BILLING_BASE_URL = 'http://localhost:5003'
APPOINTMENT_BASE_URL = 'http://localhost:5001'
