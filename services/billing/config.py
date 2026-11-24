"""Service settings; change TEAM_NUMBER here."""
SERVICE_NAME = "billing"
PORT = 5003
TEAM_NUMBER = 0
DB_CONFIG = {"host": "localhost", "port": 3306, "user": "root", "password": "", "database": "clinic_system"}
DOCTOR_BASE_URL = 'http://localhost:5002'
PATIENT_BASE_URL = 'http://localhost:5004'
BOOKING_FEE = 20 + TEAM_NUMBER
LOYALTY_THRESHOLD = 3 + (TEAM_NUMBER % 3)
LOYALTY_DISCOUNT_PERCENT = 10
