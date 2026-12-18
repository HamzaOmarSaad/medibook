# Service rules: SQL only on this service's own tables; parameterized SQL only (cursor.execute(sql, params)); conn.commit() after every INSERT/UPDATE; JSON everywhere; money rounded to 2 decimals; service calls use timeout=3 and return 503 if down.
"""Appointment service API and persistence helpers."""
from contextlib import contextmanager
from datetime import date, datetime, time
import re

from flask import Flask, jsonify, request

from common import ApiError, call_service, get_db, register_common
import config

app = Flask(__name__)
register_common(app)

APPOINTMENT_COLUMNS = (
    "appointment_id, patient_id, doctor_id, slot_id, reason, status, "
    "created_at, updated_at"
)


@contextmanager
def database_cursor():
    """Open a dictionary cursor and always release its cursor and connection."""
    connection = get_db()
    cursor = connection.cursor(dictionary=True)
    try:
        yield connection, cursor
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


def appointment_json(row):
    """Convert a database appointment row into JSON-safe API fields."""
    def format_timestamp(value):
        if isinstance(value, (date, datetime)):
            return value.isoformat()
        return value

    return {
        "appointment_id": row["appointment_id"],
        "patient_id": row["patient_id"],
        "doctor_id": row["doctor_id"],
        "slot_id": row["slot_id"],
        "reason": row["reason"],
        "status": row["status"],
        "created_at": format_timestamp(row["created_at"]),
        "updated_at": format_timestamp(row["updated_at"]),
    }


def get_appointment(cursor, appointment_id):
    """Return one appointment row, or None when it does not exist."""
    cursor.execute(
        f"SELECT {APPOINTMENT_COLUMNS} FROM appointments WHERE appointment_id = %s",
        (appointment_id,),
    )
    return cursor.fetchone()


def create_appointment(cursor, connection, patient_id, doctor_id, slot_id, reason):
    """Insert a confirmed appointment and return its persisted row."""
    cursor.execute(
        "INSERT INTO appointments (patient_id, doctor_id, slot_id, reason, status) "
        "VALUES (%s, %s, %s, %s, %s)",
        (patient_id, doctor_id, slot_id, reason, "CONFIRMED"),
    )
    appointment_id = cursor.lastrowid
    connection.commit()
    return get_appointment(cursor, appointment_id)


def update_appointment_status(
    cursor, connection, appointment_id, status, expected_status=None
):
    """Persist a status, optionally guarding a transition against races."""
    if expected_status is None:
        cursor.execute(
            "UPDATE appointments SET status = %s WHERE appointment_id = %s",
            (status, appointment_id),
        )
    else:
        cursor.execute(
            "UPDATE appointments SET status = %s "
            "WHERE appointment_id = %s AND status = %s",
            (status, appointment_id, expected_status),
        )
        if cursor.rowcount == 0:
            connection.rollback()
            return None
    connection.commit()
    return get_appointment(cursor, appointment_id)


def request_body():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        raise ApiError(400, "VALIDATION_ERROR", "Request body must be a JSON object")
    return body


def positive_id(value, field):
    """Accept JSON integers and digit strings, but reject bools and fractions."""
    if isinstance(value, bool):
        valid = False
    elif isinstance(value, int):
        valid = value > 0
    elif isinstance(value, str) and re.fullmatch(r"[0-9]+", value):
        valid = int(value) > 0
        value = int(value)
    else:
        valid = False
    if not valid:
        raise ApiError(400, "VALIDATION_ERROR", f"{field} must be a positive integer")
    return value


def dependent_request(method, base_url, path, body=None):
    """Call a configured service and normalize its JSON/error responses."""
    status, result = call_service(method, f"{base_url}{path}", body)
    if status >= 500:
        raise ApiError(503, "SERVICE_UNAVAILABLE", "A dependent service is unavailable")
    if status >= 400:
        error = result.get("error", {}) if isinstance(result, dict) else {}
        raise ApiError(
            status,
            error.get("code", "DEPENDENCY_ERROR"),
            error.get("message", "A dependent service rejected the request"),
        )
    if status not in (200, 201) or not isinstance(result, dict):
        raise ApiError(503, "SERVICE_UNAVAILABLE", "A dependent service returned an invalid response")
    return result


def notify_appointment(appointment_id, event_type):
    """Notifications are best-effort by project requirement."""
    try:
        dependent_request(
            "POST",
            config.NOTIFICATION_BASE_URL,
            "/api/notifications/send",
            {"appointment_id": appointment_id, "type": event_type},
        )
        return "SENT"
    except ApiError:
        return "FAILED"


def best_effort_release(slot_id):
    try:
        dependent_request(
            "PUT", config.DOCTOR_BASE_URL, f"/api/slots/{slot_id}/release"
        )
    except ApiError:
        # The original booking failure is the useful error to return. A failed
        # compensation is surfaced by the service's operational logs/monitoring.
        app.logger.exception("Could not release slot %s during booking compensation", slot_id)


def best_effort_cancel_invoice(appointment_id):
    """Undo an invoice if Billing persisted it before a request failure."""
    try:
        dependent_request(
            "PUT",
            config.BILLING_BASE_URL,
            f"/api/billing/invoices/{appointment_id}/cancel",
        )
    except ApiError as exc:
        # A 404 can mean invoice creation never committed. Other failures mean
        # compensation may be incomplete, so keep the reason visible in logs.
        if exc.status == 404:
            app.logger.info(
                "No invoice was available to cancel for appointment %s",
                appointment_id,
            )
        else:
            app.logger.error(
                "Could not cancel invoice for appointment %s during compensation: "
                "HTTP %s (%s): %s",
                appointment_id,
                exc.status,
                exc.code,
                exc.message,
            )


@app.post("/api/appointments/book")
def book_appointment():
    body = request_body()
    required = ("patient_id", "doctor_id", "slot_id", "reason")
    missing = [field for field in required if field not in body]
    if missing:
        raise ApiError(400, "VALIDATION_ERROR", f"Missing required field: {missing[0]}")

    patient_id = positive_id(body["patient_id"], "patient_id")
    doctor_id = positive_id(body["doctor_id"], "doctor_id")
    slot_id = positive_id(body["slot_id"], "slot_id")
    reason = body["reason"]
    if reason is not None and not isinstance(reason, str):
        raise ApiError(400, "VALIDATION_ERROR", "reason must be a string or null")
    if isinstance(reason, str) and len(reason) > 255:
        raise ApiError(400, "VALIDATION_ERROR", "reason must be 255 characters or fewer")

    dependent_request("GET", config.PATIENT_BASE_URL, f"/api/patients/{patient_id}")
    slot = dependent_request("GET", config.DOCTOR_BASE_URL, f"/api/slots/{slot_id}")
    if slot.get("doctor_id") != doctor_id:
        raise ApiError(400, "VALIDATION_ERROR", "The slot does not belong to the requested doctor")
    doctor = dependent_request("GET", config.DOCTOR_BASE_URL, f"/api/doctors/{doctor_id}")

    dependent_request("PUT", config.DOCTOR_BASE_URL, f"/api/slots/{slot_id}/reserve")
    try:
        with database_cursor() as (connection, cursor):
            appointment = create_appointment(
                cursor, connection, patient_id, doctor_id, slot_id, reason
            )
    except Exception:
        best_effort_release(slot_id)
        raise

    try:
        invoice = dependent_request(
            "POST",
            config.BILLING_BASE_URL,
            "/api/billing/invoices",
            {
                "appointment_id": appointment["appointment_id"],
                "patient_id": patient_id,
                "doctor_id": doctor_id,
            },
        )
    except ApiError as exc:
        app.logger.error(
            "Invoice creation failed for appointment %s: HTTP %s (%s): %s",
            appointment["appointment_id"],
            exc.status,
            exc.code,
            exc.message,
        )
        best_effort_release(slot_id)
        best_effort_cancel_invoice(appointment["appointment_id"])
        with database_cursor() as (connection, cursor):
            update_appointment_status(
                cursor, connection, appointment["appointment_id"], "CANCELLED"
            )
        raise ApiError(
            503,
            "SERVICE_UNAVAILABLE",
            "Invoice creation failed; the appointment was cancelled",
        ) from exc

    notification = notify_appointment(appointment["appointment_id"], "CONFIRMED")
    return jsonify(
        {
            "appointment_id": appointment["appointment_id"],
            "status": appointment["status"],
            "doctor": {
                "doctor_id": doctor_id,
                "name": doctor["name"],
                "room": doctor.get("room"),
            },
            "slot": {
                "slot_id": slot_id,
                "slot_date": slot["slot_date"],
                "start_time": slot["start_time"],
            },
            "invoice": {
                "total": invoice["total"],
                "insurance_covered": invoice["insurance_covered"],
                "booking_fee": invoice["booking_fee"],
            },
            "notification": notification,
        }
    ), 201


@app.get("/api/appointments/<int:appointment_id>")
def get_appointment_by_id(appointment_id):
    with database_cursor() as (_, cursor):
        appointment = get_appointment(cursor, appointment_id)
    if appointment is None:
        raise ApiError(404, "NOT_FOUND", f"Appointment {appointment_id} was not found")
    return jsonify(appointment_json(appointment)), 200


@app.get("/api/appointments")
def list_appointments():
    doctor_id_arg = request.args.get("doctor_id")
    if doctor_id_arg is not None:
        return list_doctor_appointments(doctor_id_arg)
    patient_id = positive_id(request.args.get("patient_id"), "patient_id")
    with database_cursor() as (_, cursor):
        cursor.execute(
            f"SELECT {APPOINTMENT_COLUMNS} FROM appointments "
            "WHERE patient_id = %s ORDER BY created_at DESC, appointment_id DESC",
            (patient_id,),
        )
        appointments = [appointment_json(row) for row in cursor.fetchall()]
    return jsonify(appointments), 200


def list_doctor_appointments(doctor_id_arg):
    """Join appointments with schedule and patient details for a date or the upcoming list."""
    doctor_id = positive_id(doctor_id_arg, "doctor_id")
    date_arg = request.args.get("date")
    if date_arg is not None:
        date_arg = date_arg.strip()
    if not date_arg:
        date_arg = None
    if date_arg is not None:
        try:
            requested_date = date.fromisoformat(date_arg)
        except ValueError as exc:
            raise ApiError(400, "VALIDATION_ERROR", "date must use YYYY-MM-DD format") from exc
        if requested_date.isoformat() != date_arg:
            raise ApiError(400, "VALIDATION_ERROR", "date must use YYYY-MM-DD format")

    with database_cursor() as (_, cursor):
        if date_arg is None:
            cursor.execute(
                f"SELECT {APPOINTMENT_COLUMNS} FROM appointments "
                "WHERE doctor_id = %s AND status = 'CONFIRMED' ORDER BY appointment_id",
                (doctor_id,),
            )
        else:
            cursor.execute(
                f"SELECT {APPOINTMENT_COLUMNS} FROM appointments "
                "WHERE doctor_id = %s ORDER BY appointment_id",
                (doctor_id,),
            )
        appointments = [appointment_json(row) for row in cursor.fetchall()]

    enriched = []
    now = datetime.now()
    for appointment in appointments:
        slot = dependent_request(
            "GET", config.DOCTOR_BASE_URL, f"/api/slots/{appointment['slot_id']}"
        )
        if slot.get("doctor_id") != doctor_id:
            raise ApiError(503, "SERVICE_UNAVAILABLE", "Doctor service returned an invalid slot")
        slot_date = slot.get("slot_date")
        if isinstance(slot_date, date):
            slot_date = slot_date.isoformat()
        slot_time = slot.get("start_time")
        if date_arg is not None:
            if slot_date != date_arg:
                continue
        else:
            try:
                appointment_at = datetime.combine(
                    date.fromisoformat(slot_date), time.fromisoformat(slot_time)
                )
            except (TypeError, ValueError) as exc:
                raise ApiError(
                    503, "SERVICE_UNAVAILABLE", "Doctor service returned an invalid slot date or time"
                ) from exc
            if appointment_at <= now:
                continue
        patient = dependent_request(
            "GET", config.PATIENT_BASE_URL,
            f"/api/patients/{appointment['patient_id']}",
        )
        enriched.append({
            **appointment,
            "slot": {
                "slot_id": slot.get("slot_id"),
                "slot_date": slot_date,
                "start_time": slot_time,
            },
            "patient_name": patient.get("name"),
        })
    enriched.sort(key=lambda item: (
        item["slot"]["slot_date"], item["slot"]["start_time"]
    ))
    return jsonify(enriched), 200


@app.put("/api/appointments/<int:appointment_id>/cancel")
def cancel_appointment(appointment_id):
    with database_cursor() as (connection, cursor):
        appointment = get_appointment(cursor, appointment_id)
        if appointment is None:
            raise ApiError(404, "NOT_FOUND", f"Appointment {appointment_id} was not found")
        if appointment["status"] != "CONFIRMED":
            raise ApiError(409, "INVALID_STATUS", "Only confirmed appointments can be cancelled")

    # Do dependency work before committing the local state. If Billing fails,
    # restore the released slot so the confirmed appointment remains bookable.
    dependent_request(
        "PUT", config.DOCTOR_BASE_URL, f"/api/slots/{appointment['slot_id']}/release"
    )
    try:
        dependent_request(
            "PUT",
            config.BILLING_BASE_URL,
            f"/api/billing/invoices/{appointment_id}/cancel",
        )
    except ApiError:
        try:
            dependent_request(
                "PUT", config.DOCTOR_BASE_URL,
                f"/api/slots/{appointment['slot_id']}/reserve",
            )
        except ApiError:
            app.logger.exception(
                "Could not restore slot %s after invoice cancellation failed",
                appointment["slot_id"],
            )
        raise

    with database_cursor() as (connection, cursor):
        appointment = update_appointment_status(
            cursor, connection, appointment_id, "CANCELLED", expected_status="CONFIRMED"
        )
        if appointment is None:
            # A concurrent transition won after dependencies completed. Record
            # the conflict; the slot may be restored, while Billing has no
            # invoice-reopen operation to compensate this rare race.
            try:
                dependent_request(
                    "PUT", config.DOCTOR_BASE_URL,
                    f"/api/slots/{get_appointment(cursor, appointment_id)['slot_id']}/reserve",
                )
            except ApiError:
                app.logger.exception("Could not restore slot after cancellation race")
            raise ApiError(409, "INVALID_STATUS", "Only confirmed appointments can be cancelled")
    notify_appointment(appointment_id, "CANCELLED")
    return jsonify(appointment_json(appointment)), 200


@app.put("/api/appointments/<int:appointment_id>/complete")
def complete_appointment(appointment_id):
    with database_cursor() as (connection, cursor):
        appointment = get_appointment(cursor, appointment_id)
        if appointment is None:
            raise ApiError(404, "NOT_FOUND", f"Appointment {appointment_id} was not found")
        if appointment["status"] != "CONFIRMED":
            raise ApiError(409, "INVALID_STATUS", "Only confirmed appointments can be completed")
        appointment = update_appointment_status(
            cursor,
            connection,
            appointment_id,
            "COMPLETED",
            expected_status="CONFIRMED",
        )
        if appointment is None:
            raise ApiError(409, "INVALID_STATUS", "Only confirmed appointments can be completed")

    try:
        dependent_request(
            "PUT",
            config.PATIENT_BASE_URL,
            f"/api/patients/{appointment['patient_id']}/visits",
        )
    except ApiError as exc:
        # Keep the appointment confirmed if the required visit-counter update
        # cannot be completed, allowing a safe retry after Patient recovers.
        try:
            with database_cursor() as (connection, cursor):
                cursor.execute(
                    "UPDATE appointments SET status = 'CONFIRMED' "
                    "WHERE appointment_id = %s AND status = 'COMPLETED'",
                    (appointment_id,),
                )
                connection.commit()
        except Exception:
            app.logger.exception(
                "Could not restore appointment %s after visit update failed",
                appointment_id,
            )
        raise ApiError(
            503, "SERVICE_UNAVAILABLE", "Patient service is unavailable; completion was reverted"
        ) from exc
    notify_appointment(appointment_id, "COMPLETED")
    return jsonify(appointment_json(appointment)), 200

if __name__ == "__main__": app.run(host="0.0.0.0", port=config.PORT)


