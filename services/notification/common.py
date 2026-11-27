# Service rules: SQL only on this service's own tables; parameterized SQL only (cursor.execute(sql, params)); conn.commit() after every INSERT/UPDATE; JSON everywhere; money rounded to 2 decimals; service calls use timeout=3 and return 503 if down.
from decimal import Decimal, ROUND_HALF_UP
from datetime import date, timedelta
import requests
import mysql.connector
from flask import jsonify
from werkzeug.exceptions import HTTPException
import config

class ApiError(Exception):
    def __init__(self, status, code, message):
        super().__init__(message); self.status=status; self.code=code; self.message=message

def register_common(app):
    @app.errorhandler(ApiError)
    def api_error(e): return jsonify(error={"code":e.code,"message":e.message}), e.status
    @app.errorhandler(HTTPException)
    def http_error(e):
        status = e.code or 500
        known_errors = {
            400: ("VALIDATION_ERROR", "Invalid request"),
            401: ("UNAUTHORIZED", "Authentication required"),
            403: ("FORBIDDEN", "Request is not allowed"),
            404: ("NOT_FOUND", "Resource not found"),
            405: ("VALIDATION_ERROR", "Method not allowed"),
            409: ("CONFLICT", "Request conflicts with the current resource state"),
            413: ("VALIDATION_ERROR", "Request body is too large"),
            415: ("VALIDATION_ERROR", "Unsupported request content type"),
            422: ("VALIDATION_ERROR", "Request could not be processed"),
        }
        code, message = known_errors.get(
            status, ("HTTP_ERROR", "HTTP request failed")
        )
        return jsonify(error={"code": code, "message": message}), status
    @app.errorhandler(mysql.connector.Error)
    def db_error(e): return jsonify(error={"code":"SERVICE_UNAVAILABLE","message":"Database unavailable"}),503
    @app.errorhandler(Exception)
    def unexpected(e): return jsonify(error={"code":"INTERNAL_ERROR","message":"Unexpected server error"}),500
    @app.get("/health")
    def health(): return jsonify(service=config.SERVICE_NAME,status="UP"),200

def get_db():
    try: return mysql.connector.connect(**config.DB_CONFIG)
    except mysql.connector.Error as exc: raise ApiError(503,"SERVICE_UNAVAILABLE","Database unavailable") from exc

def money(value): return float(Decimal(value).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
def fmt_date(value): return value.isoformat() if isinstance(value,date) else value
def fmt_time(value):
    if isinstance(value,timedelta):
        seconds=int(value.total_seconds()); return f"{seconds//3600:02d}:{(seconds%3600)//60:02d}"
    return value
def parse_positive_int(value, field):
    try: result=int(value)
    except (TypeError,ValueError): raise ApiError(400,"VALIDATION_ERROR",f"{field} must be a positive integer")
    if result<=0: raise ApiError(400,"VALIDATION_ERROR",f"{field} must be a positive integer")
    return result
def call_service(method,url,json_body=None):
    try:
        response=requests.request(method,url,json=json_body,timeout=3)
        try: body=response.json()
        except ValueError: body={}
        return response.status_code,body
    except (requests.ConnectionError,requests.Timeout) as exc:
        raise ApiError(503,"SERVICE_UNAVAILABLE","Dependent service is unavailable") from exc
