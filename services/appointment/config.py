"""Service settings; change TEAM_NUMBER here."""
SERVICE_NAME = "appointment"
PORT = 5001
TEAM_NUMBER = 0
DB_CONFIG = {"host": "localhost", "port": 3306, "user": "root", "password": "", "database": "clinic_system"}
DOCTOR_BASE_URL = 'http://localhost:5002'
BILLING_BASE_URL = 'http://localhost:5003'
PATIENT_BASE_URL = 'http://localhost:5004'
NOTIFICATION_BASE_URL = 'http://localhost:5005'
