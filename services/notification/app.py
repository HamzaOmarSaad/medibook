# Service rules: SQL only on this service's own tables; parameterized SQL only (cursor.execute(sql, params)); conn.commit() after every INSERT/UPDATE; JSON everywhere; money rounded to 2 decimals; service calls use timeout=3 and return 503 if down.
"""Notification service skeleton."""
from flask import Flask
from common import ApiError, register_common
import config

app = Flask(__name__)
register_common(app)
# Notification Phase 2 TODO endpoints: POST /api/notifications/appointment-confirmed, POST /api/notifications/appointment-cancelled, GET /api/notifications/appointments/{id}. Phase 3 TODO: delivery retry and reporting endpoints.
# Phase 3 TODO: remaining integration and reporting endpoints.

if __name__ == "__main__": app.run(host="0.0.0.0", port=config.PORT)


