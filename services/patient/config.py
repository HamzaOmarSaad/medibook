"""Patient service settings."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from team_config import TEAM_NUMBER, load_service_env

SERVICE_NAME = "patient"
PORT = 5004
_ENV = load_service_env(Path(__file__).resolve().parent)
DB_CONFIG = {
    "host": _ENV.get("CLINIC_DB_HOST", "localhost"),
    "port": int(_ENV.get("CLINIC_DB_PORT", "3306")),
    "user": _ENV.get("CLINIC_DB_USER", "clinic_user"),
    "password": _ENV.get("CLINIC_DB_PASSWORD", ""),
    "database": "clinic_system",
}
BILLING_BASE_URL = 'http://localhost:5003'
APPOINTMENT_BASE_URL = 'http://localhost:5001'
