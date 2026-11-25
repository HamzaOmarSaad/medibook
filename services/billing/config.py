"""Billing service settings."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from team_config import TEAM_NUMBER

SERVICE_NAME = "billing"
PORT = 5003
DB_CONFIG = {
    "host": os.environ.get("CLINIC_DB_HOST", "localhost"),
    "port": int(os.environ.get("CLINIC_DB_PORT", "3306")),
    "user": os.environ.get("CLINIC_DB_USER", "clinic_user"),
    "password": os.environ.get("CLINIC_DB_PASSWORD", ""),
    "database": "clinic_system",
}
DOCTOR_BASE_URL = 'http://localhost:5002'
PATIENT_BASE_URL = 'http://localhost:5004'
BOOKING_FEE = 20 + TEAM_NUMBER
LOYALTY_THRESHOLD = 3 + (TEAM_NUMBER % 3)
LOYALTY_DISCOUNT_PERCENT = 10
