"""Appointment service settings."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from team_config import TEAM_NUMBER

SERVICE_NAME = "appointment"
PORT = 5001
DB_CONFIG = {"host": "localhost", "port": 3306, "user": "root", "password": "", "database": "clinic_system"}
DOCTOR_BASE_URL = 'http://localhost:5002'
BILLING_BASE_URL = 'http://localhost:5003'
PATIENT_BASE_URL = 'http://localhost:5004'
NOTIFICATION_BASE_URL = 'http://localhost:5005'
