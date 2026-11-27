"""Patient service."""
from contextlib import contextmanager
import re
from urllib.parse import quote

import mysql.connector
from flask import Flask, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

from common import ApiError, call_service, get_db, register_common
import config

app = Flask(__name__)
register_common(app)

PATIENT_COLUMNS = (
    "patient_id, name, email, phone, insurance_plan_code, completed_visits"
)


@contextmanager
def database_cursor():
    connection = get_db()
    cursor = connection.cursor(dictionary=True)
    try:
        yield connection, cursor
    finally:
        cursor.close()
        connection.close()


def get_patient(cursor, patient_id):
    cursor.execute(
        f"SELECT {PATIENT_COLUMNS} FROM patients WHERE patient_id = %s",
        (patient_id,),
    )
    return cursor.fetchone()


def validate_request_body():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        raise ApiError(400, "VALIDATION_ERROR", "Request body must be a JSON object")
    return body


@app.route("/api/health", methods=["GET"])
def health_check():
    return "OK", 200


@app.route("/api/patients/register", methods=["POST"])
def register_patient():
    body = validate_request_body()
    name = body.get("name")
    email = body.get("email")
    phone = body.get("phone")
    password = body.get("password")
    plan_code = body.get("insurance_plan_code")

    if not isinstance(name, str) or not name.strip():
        raise ApiError(400, "VALIDATION_ERROR", "name must not be empty")
    if not isinstance(email, str) or "@" not in email:
        raise ApiError(400, "VALIDATION_ERROR", "email must contain @")
    if not isinstance(phone, str) or re.fullmatch(r"01\d{9}", phone) is None:
        raise ApiError(
            400,
            "VALIDATION_ERROR",
            "phone must be 11 digits and start with 01",
        )
    if not isinstance(password, str) or len(password) < 6:
        raise ApiError(
            400,
            "VALIDATION_ERROR",
            "password must be at least 6 characters",
        )
    if plan_code is not None and (
        not isinstance(plan_code, str) or not plan_code.strip()
    ):
        raise ApiError(400, "VALIDATION_ERROR", "insurance_plan_code is invalid")

    name = name.strip()
    email = email.strip()
    if plan_code is not None:
        plan_code = plan_code.strip()
        status, _ = call_service(
            "GET",
            f"{config.BILLING_BASE_URL}/api/billing/plans/{quote(plan_code, safe='')}",
        )
        if status == 404:
            raise ApiError(400, "VALIDATION_ERROR", "Insurance plan was not found")
        if status != 200:
            raise ApiError(503, "SERVICE_UNAVAILABLE", "Billing service is unavailable")

    with database_cursor() as (connection, cursor):
        cursor.execute("SELECT patient_id FROM patients WHERE email = %s", (email,))
        if cursor.fetchone() is not None:
            raise ApiError(409, "EMAIL_EXISTS", "Email is already registered")

        try:
            cursor.execute(
                "INSERT INTO patients "
                "(name, email, phone, password_hash, insurance_plan_code) "
                "VALUES (%s, %s, %s, %s, %s)",
                (
                    name,
                    email,
                    phone,
                    generate_password_hash(password),
                    plan_code,
                ),
            )
        except mysql.connector.IntegrityError as exc:
            if exc.errno == 1062:
                raise ApiError(
                    409,
                    "EMAIL_EXISTS",
                    "Email is already registered",
                ) from exc
            raise

        connection.commit()
        patient = {
            "patient_id": cursor.lastrowid,
            "name": name,
            "email": email,
            "phone": phone,
            "insurance_plan_code": plan_code,
            "completed_visits": 0,
        }
        return jsonify(patient), 201


@app.route("/api/patients/login", methods=["POST"])
def login_patient():
    body = validate_request_body()
    email = body.get("email")
    password = body.get("password")
    if (
        not isinstance(email, str)
        or not email.strip()
        or not isinstance(password, str)
        or not password
    ):
        raise ApiError(400, "VALIDATION_ERROR", "email and password are required")

    with database_cursor() as (_, cursor):
        cursor.execute(
            "SELECT patient_id, name, password_hash FROM patients WHERE email = %s",
            (email.strip(),),
        )
        patient = cursor.fetchone()
        if patient is None or not check_password_hash(
            patient["password_hash"],
            password,
        ):
            raise ApiError(401, "INVALID_CREDENTIALS", "Invalid email or password")
        return jsonify(
            {"patient_id": patient["patient_id"], "name": patient["name"]}
        ), 200


@app.route("/api/patients/<int:patient_id>", methods=["GET"])
def get_patient_profile(patient_id):
    with database_cursor() as (_, cursor):
        patient = get_patient(cursor, patient_id)
        if patient is None:
            raise ApiError(404, "NOT_FOUND", f"Patient {patient_id} was not found")
        return jsonify(patient), 200


# @app.route("/api/patients/<int:patient_id>/appointments", methods=["GET"])
# def get_patient_appointments(patient_id):
#     with database_cursor() as (_, cursor):
#         patient = get_patient(cursor, patient_id)
#         if patient is None:
#             raise ApiError(404, "NOT_FOUND", f"Patient {patient_id} was not found")

#     status, appointments = call_service(
#         "GET",
#         f"{config.APPOINTMENT_BASE_URL}/api/appointments?patient_id={patient_id}",
#     )
#     if status != 200 or not isinstance(appointments, list):
#         raise ApiError(
#             503,
#             "SERVICE_UNAVAILABLE",
#             "Appointment service is unavailable",
#         )
#     return jsonify({"patient": patient, "appointments": appointments}), 200


@app.route("/api/patients/<int:patient_id>/visits", methods=["PUT"])
def increment_patient_visits(patient_id):
    with database_cursor() as (connection, cursor):
        cursor.execute(
            "UPDATE patients SET completed_visits = completed_visits + 1 "
            "WHERE patient_id = %s",
            (patient_id,),
        )
        connection.commit()
        if cursor.rowcount == 0:
            raise ApiError(404, "NOT_FOUND", f"Patient {patient_id} was not found")
        patient = get_patient(cursor, patient_id)
        return jsonify(
            {
                "patient_id": patient["patient_id"],
                "completed_visits": patient["completed_visits"],
            }
        ), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=config.PORT)
