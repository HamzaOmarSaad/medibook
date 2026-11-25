"""Doctor service settings."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from team_config import TEAM_NUMBER

SERVICE_NAME = "doctor"
PORT = 5002
DB_CONFIG = {"host": "localhost", "port": 3306, "user": "root", "password": "", "database": "clinic_system"}

