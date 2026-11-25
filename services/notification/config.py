"""Notification service settings."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from team_config import TEAM_NUMBER

SERVICE_NAME = "notification"
PORT = 5005
DB_CONFIG = {"host": "localhost", "port": 3306, "user": "root", "password": "", "database": "clinic_system"}
APPOINTMENT_BASE_URL = 'http://localhost:5001'
PATIENT_BASE_URL = 'http://localhost:5004'
DOCTOR_BASE_URL = 'http://localhost:5002'
BILLING_BASE_URL = 'http://localhost:5003'
CLINIC_NAME = f"MediBook-{TEAM_NUMBER}"
