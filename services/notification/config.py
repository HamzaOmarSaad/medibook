"""Notification service settings."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from team_config import TEAM_NUMBER

SERVICE_NAME = "notification"
PORT = 5005
DB_CONFIG = {
    "host": os.environ.get("CLINIC_DB_HOST", "localhost"),
    "port": int(os.environ.get("CLINIC_DB_PORT", "3306")),
    "user": os.environ.get("CLINIC_DB_USER", "clinic_user"),
    "password": os.environ.get("CLINIC_DB_PASSWORD", ""),
    "database": "clinic_system",
}
APPOINTMENT_BASE_URL = 'http://127.0.0.1:5001'
PATIENT_BASE_URL = 'http://127.0.0.1:5004'
DOCTOR_BASE_URL = 'http://127.0.0.1:5002'
BILLING_BASE_URL = 'http://127.0.0.1:5003'
CLINIC_NAME = f"MediBook-{TEAM_NUMBER}"

NOTIFICATION_TYPES = ("CONFIRMED", "CANCELLED", "COMPLETED")
NOTIFICATION_CHANNELS = ("EMAIL", "SMS")
