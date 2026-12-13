# Service rules: SQL only on this service's own tables; parameterized SQL only (cursor.execute(sql, params)); conn.commit() after every INSERT/UPDATE; JSON everywhere; money rounded to 2 decimals; service calls use timeout=3 and return 503 if down.
"""Billing service: insurance plans, price quotes, and invoices."""
from contextlib import contextmanager
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

import mysql.connector
from flask import Flask, jsonify, request

from common import (
    ApiError,
    call_service,
    get_db,
    money,
    parse_positive_int,
    register_common,
)
import config

app = Flask(__name__)
register_common(app)

CENT = Decimal("0.01")


@contextmanager
def database_cursor():
    connection = get_db()
    cursor = connection.cursor(dictionary=True)
    try:
        yield connection, cursor
    finally:
        cursor.close()
        connection.close()


def request_body():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        raise ApiError(400, "VALIDATION_ERROR", "Request body must be a JSON object")
    return body


def cents(value):
    try:
        return Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP)
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ApiError(
            503,
            "SERVICE_UNAVAILABLE",
            "A dependent service returned invalid data",
        ) from exc


def dependent_get(url, label):
    status, body = call_service("GET", url)
    if status == 404:
        raise ApiError(404, "NOT_FOUND", f"{label} was not found")
    if status != 200 or not isinstance(body, dict):
        raise ApiError(503, "SERVICE_UNAVAILABLE", f"{label} service is unavailable")
    return body


def calculate_quote(patient_id, doctor_id):
    doctor = dependent_get(
        f"{config.DOCTOR_BASE_URL}/api/doctors/{doctor_id}", "Doctor"
    )
    patient = dependent_get(
        f"{config.PATIENT_BASE_URL}/api/patients/{patient_id}", "Patient"
    )
    if "consultation_fee" not in doctor or "completed_visits" not in patient:
        raise ApiError(
            503,
            "SERVICE_UNAVAILABLE",
            "A dependent service returned invalid data",
        )

    fee = cents(doctor["consultation_fee"])
    try:
        completed_visits = int(patient["completed_visits"])
    except (TypeError, ValueError) as exc:
        raise ApiError(
            503,
            "SERVICE_UNAVAILABLE",
            "Patient service returned invalid data",
        ) from exc
    discount = (
        cents(fee * Decimal(config.LOYALTY_DISCOUNT_PERCENT) / Decimal(100))
        if completed_visits >= config.LOYALTY_THRESHOLD
        else Decimal("0.00")
    )
    after_discount = cents(fee - discount)
    plan_code = patient.get("insurance_plan_code")
    covered = Decimal("0.00")

    if plan_code:
        with database_cursor() as (_, cursor):
            cursor.execute(
                "SELECT plan_code, coverage_percent, max_coverage "
                "FROM insurance_plans WHERE plan_code = %s",
                (plan_code,),
            )
            plan = cursor.fetchone()
        if plan is None:
            raise ApiError(404, "NOT_FOUND", f"Insurance plan {plan_code} was not found")
        coverage_percent = cents(plan["coverage_percent"])
        max_coverage = cents(plan["max_coverage"])
        covered = min(
            cents(after_discount * coverage_percent / Decimal(100)),
            max_coverage,
        )

    booking_fee = cents(config.BOOKING_FEE)
    total = cents(after_discount - covered + booking_fee)
    return {
        "patient_id": patient_id,
        "doctor_id": doctor_id,
        "consultation_fee": money(fee),
        "loyalty_discount": money(discount),
        "insurance_plan": plan_code,
        "insurance_covered": money(covered),
        "booking_fee": money(booking_fee),
        "total": money(total),
    }


def invoice_json(row):
    return {
        "invoice_id": row["invoice_id"],
        "appointment_id": row["appointment_id"],
        "patient_id": row["patient_id"],
        "consultation_fee": money(row["consultation_fee"]),
        "loyalty_discount": money(row["loyalty_discount"]),
        "insurance_covered": money(row["insurance_covered"]),
        "booking_fee": money(row["booking_fee"]),
        "total": money(row["total"]),
        "status": row["status"],
    }


@app.route("/api/billing/plans/<string:plan_code>", methods=["GET"])
def get_plan(plan_code):
    """Return one insurance plan by its code."""
    connection = get_db()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT plan_code, plan_name, coverage_percent, max_coverage "
            "FROM insurance_plans WHERE plan_code = %s",
            (plan_code,),
        )
        plan = cursor.fetchone()
        if plan is None:
            raise ApiError(404, "NOT_FOUND", f"Insurance plan {plan_code} was not found")

        return jsonify(
            plan_code=plan["plan_code"],
            plan_name=plan["plan_name"],
            coverage_percent=money(plan["coverage_percent"]),
            max_coverage=money(plan["max_coverage"]),
        ), 200
    finally:
        cursor.close()
        connection.close()


@app.post("/api/billing/quote")
def quote():
    body = request_body()
    patient_id = parse_positive_int(body.get("patient_id"), "patient_id")
    doctor_id = parse_positive_int(body.get("doctor_id"), "doctor_id")
    return jsonify(calculate_quote(patient_id, doctor_id)), 200


@app.post("/api/billing/invoices")
def create_invoice():
    body = request_body()
    appointment_id = parse_positive_int(body.get("appointment_id"), "appointment_id")
    patient_id = parse_positive_int(body.get("patient_id"), "patient_id")
    doctor_id = parse_positive_int(body.get("doctor_id"), "doctor_id")
    quote_data = calculate_quote(patient_id, doctor_id)

    with database_cursor() as (connection, cursor):
        try:
            cursor.execute(
                "INSERT INTO invoices "
                "(appointment_id, patient_id, consultation_fee, loyalty_discount, "
                "insurance_covered, booking_fee, total) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (
                    appointment_id,
                    patient_id,
                    quote_data["consultation_fee"],
                    quote_data["loyalty_discount"],
                    quote_data["insurance_covered"],
                    quote_data["booking_fee"],
                    quote_data["total"],
                ),
            )
        except mysql.connector.IntegrityError as exc:
            if exc.errno == 1062:
                raise ApiError(
                    409,
                    "INVOICE_EXISTS",
                    f"Appointment {appointment_id} already has an invoice",
                ) from exc
            raise
        connection.commit()
        cursor.execute(
            "SELECT invoice_id, appointment_id, patient_id, consultation_fee, "
            "loyalty_discount, insurance_covered, booking_fee, total, status "
            "FROM invoices WHERE invoice_id = %s",
            (cursor.lastrowid,),
        )
        invoice = cursor.fetchone()

    return jsonify(invoice_json(invoice)), 201


@app.get("/api/billing/invoices/<int:appointment_id>")
def get_invoice(appointment_id):
    with database_cursor() as (_, cursor):
        cursor.execute(
            "SELECT invoice_id, appointment_id, patient_id, consultation_fee, "
            "loyalty_discount, insurance_covered, booking_fee, total, status "
            "FROM invoices WHERE appointment_id = %s",
            (appointment_id,),
        )
        invoice = cursor.fetchone()
        if invoice is None:
            raise ApiError(
                404,
                "NOT_FOUND",
                f"Invoice for appointment {appointment_id} was not found",
            )
        return jsonify(invoice_json(invoice)), 200


@app.put("/api/billing/invoices/<int:appointment_id>/cancel")
def cancel_invoice(appointment_id):
    """Cancel an issued invoice for an appointment exactly once."""
    with database_cursor() as (connection, cursor):
        cursor.execute(
            "SELECT invoice_id, appointment_id, patient_id, consultation_fee, "
            "loyalty_discount, insurance_covered, booking_fee, total, status "
            "FROM invoices WHERE appointment_id = %s",
            (appointment_id,),
        )
        invoice = cursor.fetchone()
        if invoice is None:
            raise ApiError(
                404,
                "NOT_FOUND",
                f"Invoice for appointment {appointment_id} was not found",
            )
        if invoice["status"] != "ISSUED":
            raise ApiError(
                409,
                "INVALID_STATUS",
                f"Invoice for appointment {appointment_id} is not issued",
            )

        # Guard the write itself so simultaneous cancellation requests cannot
        # both transition the same invoice from ISSUED to CANCELLED.
        cursor.execute(
            "UPDATE invoices SET status = 'CANCELLED' "
            "WHERE appointment_id = %s AND status = 'ISSUED'",
            (appointment_id,),
        )
        if cursor.rowcount == 0:
            raise ApiError(
                409,
                "INVALID_STATUS",
                f"Invoice for appointment {appointment_id} is not issued",
            )
        connection.commit()

        cursor.execute(
            "SELECT invoice_id, appointment_id, patient_id, consultation_fee, "
            "loyalty_discount, insurance_covered, booking_fee, total, status "
            "FROM invoices WHERE appointment_id = %s",
            (appointment_id,),
        )
        invoice = cursor.fetchone()

    return jsonify(invoice_json(invoice)), 200


if __name__ == "__main__": app.run(host="0.0.0.0", port=config.PORT)
