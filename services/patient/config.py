"""Service settings; change TEAM_NUMBER here."""
SERVICE_NAME = "patient"
PORT = 5004
TEAM_NUMBER = 0
DB_CONFIG = {"host": "localhost", "port": 3306, "user": "root", "password": "", "database": "clinic_system"}
BILLING_BASE_URL = 'http://localhost:5003'
APPOINTMENT_BASE_URL = 'http://localhost:5001'
