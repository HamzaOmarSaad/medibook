"""Patient service settings."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from team_config import TEAM_NUMBER

SERVICE_NAME = "patient"
PORT = 5004
DB_CONFIG = {"host": "localhost", "port": 3306, "user": "root", "password": "", "database": "clinic_system"}
BILLING_BASE_URL = 'http://localhost:5003'
APPOINTMENT_BASE_URL = 'http://localhost:5001'
