"""Notification service."""

from datetime import datetime

from flask import Flask, jsonify, request

import config
from common import (
    ApiError,
    register_common,
    get_db,
    call_service,
    money,
    fmt_date,
    fmt_time,
    parse_positive_int,
)

app = Flask(__name__)
register_common(app)


# --------------------------------------------------
# Service communication
# --------------------------------------------------

def get_service_data(base_url, endpoint):
    """Fetch data from another service."""

    status, body = call_service(
        "GET",
        f"{base_url}{endpoint}"
    )

    if status == 404:
        raise ApiError(404, "NOT_FOUND", "Requested resource not found")

    if status >= 500:
        raise ApiError(
            503,
            "SERVICE_UNAVAILABLE",
            "Dependent service is unavailable"
        )

    if status >= 400:
        error = body.get("error", {})
        message = error.get("message", "Dependent service request failed")

        raise ApiError(status, "DEPENDENCY_ERROR", message)

    return body


def extract(data, key):
    """
    Extract a field from a response.

    Supports both flat responses and nested responses.
    """

    if isinstance(data, dict):

        if key in data:
            return data[key]

        for value in data.values():
            result = extract(value, key)

            if result is not None:
                return result

    return None





def serialize_notification(n):
    sent_at = n.get("sent_at")
    if isinstance(sent_at, datetime):
        n["sent_at"] = sent_at.isoformat()
    return n


# --------------------------------------------------
# GET /api/notifications/appointments/{id}
# --------------------------------------------------

@app.get("/api/notifications/appointments/<appointment_id>")
def get_notifications_for_appointment(appointment_id):

    appointment_id = parse_positive_int(appointment_id, "appointment_id")

    connection = get_db()
    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        sql = """
            SELECT
                notification_id,
                appointment_id,
                patient_id,
                channel,
                type,
                message,
                sent_at
            FROM notification_log
            WHERE appointment_id = %s
            ORDER BY sent_at DESC, notification_id DESC
        """

        cursor.execute(sql, (appointment_id,))
        notifications = [serialize_notification(n) for n in cursor.fetchall()]

        return jsonify(notifications), 200

    finally:
        if cursor:
            cursor.close()

        connection.close()


# --------------------------------------------------
# Retrieve information from other services
# --------------------------------------------------

def get_appointment(appointment_id):
    return get_service_data(
        config.APPOINTMENT_BASE_URL,
        f"/api/appointments/{appointment_id}"
    )


def get_patient(patient_id):
    return get_service_data(
        config.PATIENT_BASE_URL,
        f"/api/patients/{patient_id}"
    )


def get_doctor(doctor_id):
    return get_service_data(
        config.DOCTOR_BASE_URL,
        f"/api/doctors/{doctor_id}"
    )


def get_slot(slot_id):
    return get_service_data(
        config.DOCTOR_BASE_URL,
        f"/api/slots/{slot_id}"
    )


def get_invoice(appointment_id):
    return get_service_data(
        config.BILLING_BASE_URL,
        f"/api/billing/invoices/{appointment_id}"
    )


# --------------------------------------------------
# Generate notification messages
# --------------------------------------------------

def generate_messages(
    appointment_id,
    notification_type,
    patient,
    doctor,
    slot,
    invoice=None
):
    """Build the email and SMS messages."""

    patient_name = extract(patient, "name")
    patient_email = extract(patient, "email")
    patient_phone = extract(patient, "phone")

    doctor_name = extract(doctor, "name")
    doctor_room = extract(doctor, "room")

    slot_date = extract(slot, "slot_date")
    slot_time = extract(slot, "start_time")

    if not all([
        patient_name,
        patient_email,
        patient_phone,
        doctor_name,
        doctor_room,
        slot_date,
        slot_time
    ]):
        raise ApiError(
            503,
            "INVALID_SERVICE_RESPONSE",
            "A dependent service returned incomplete information"
        )

    slot_date = fmt_date(slot_date)
    slot_time = fmt_time(slot_time)

    if notification_type == "CONFIRMED":

        invoice_total = extract(invoice, "total")

        if invoice_total is None:
            raise ApiError(
                503,
                "INVALID_SERVICE_RESPONSE",
                "Billing service did not return the invoice total"
            )

        invoice_total = money(invoice_total)

        email_subject = (
            f"[{config.CLINIC_NAME}] "
            f"Appointment #{appointment_id} confirmed"
        )

        email_message = (
            f"Dear {patient_name}, your appointment with "
            f"{doctor_name} is on {slot_date} at {slot_time}, "
            f"room {doctor_room}. "
            f"Amount due: {invoice_total:.2f} EGP."
        )

        sms_message = (
            f"{config.CLINIC_NAME}: Appt #{appointment_id} confirmed "
            f"{slot_date} {slot_time}. "
            f"Pay {invoice_total:.2f} EGP."
        )

    elif notification_type == "CANCELLED":

        email_subject = (
            f"[{config.CLINIC_NAME}] "
            f"Appointment #{appointment_id} cancelled"
        )

        email_message = (
            f"Dear {patient_name}, your appointment with "
            f"{doctor_name} scheduled for {slot_date} at "
            f"{slot_time} has been cancelled."
        )

        sms_message = (
            f"{config.CLINIC_NAME}: Appt #{appointment_id} "
            f"with {doctor_name} on {slot_date} "
            f"at {slot_time} has been cancelled."
        )

    elif notification_type == "COMPLETED":

        email_subject = (
            f"[{config.CLINIC_NAME}] "
            f"Appointment #{appointment_id} completed"
        )

        email_message = (
            f"Dear {patient_name}, your appointment with "
            f"{doctor_name} on {slot_date} at {slot_time} "
            f"has been marked as completed. Thank you for "
            f"choosing {config.CLINIC_NAME}."
        )

        sms_message = (
            f"{config.CLINIC_NAME}: Appt #{appointment_id} "
            f"with {doctor_name} has been completed. Thank you!"
        )

    else:
        raise ApiError(
            400,
            "VALIDATION_ERROR",
            "Unsupported notification type"
        )

    return {
        "email": {
            "recipient": patient_email,
            "subject": email_subject,
            "message": email_message
        },
        "sms": {
            "recipient": patient_phone,
            "message": sms_message
        }
    }


# --------------------------------------------------
# Save notifications
# --------------------------------------------------

def save_notifications(
    appointment_id,
    patient_id,
    notification_type,
    messages
):
    """Print and save the email and SMS notifications."""

    connection = get_db()
    cursor = None

    try:
        cursor = connection.cursor()

        notifications = [
            ("EMAIL", messages["email"]["message"]),
            ("SMS", messages["sms"]["message"])
        ]

        for channel, message in notifications:

            sql = """
                INSERT INTO notification_log
                (
                    appointment_id,
                    patient_id,
                    channel,
                    type,
                    message,
                    sent_at
                )
                VALUES (%s, %s, %s, %s, %s, NOW())
            """

            cursor.execute(
                sql,
                (
                    appointment_id,
                    patient_id,
                    channel,
                    notification_type,
                    message
                )
            )

        connection.commit()

        print("\n========== EMAIL ==========")
        print(f"EMAIL TO: {messages['email']['recipient']}")
        print(f"Subject: {messages['email']['subject']}")
        print(f"Body: {messages['email']['message']}")

        print("\n=========== SMS ===========")
        print(
            f"SMS TO: {messages['sms']['recipient']} | "
            f"{messages['sms']['message']}"
        )

    finally:
        if cursor:
            cursor.close()

        connection.close()


# --------------------------------------------------
# POST /api/notifications/send
# --------------------------------------------------

@app.post("/api/notifications/send")
def send_notification():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        raise ApiError(
            400,
            "VALIDATION_ERROR",
            "Request body must be valid JSON"
        )

    appointment_id = parse_positive_int(
        data.get("appointment_id"),
        "appointment_id"
    )

    notification_type = data.get("type")

    if not isinstance(notification_type, str):
        raise ApiError(
            400,
            "VALIDATION_ERROR",
            "Notification type is required"
        )

    notification_type = notification_type.upper()

    if notification_type not in config.NOTIFICATION_TYPES:
        raise ApiError(
            400,
            "VALIDATION_ERROR",
            "Unsupported notification type"
        )

    # 1. Get appointment information.
    appointment = get_appointment(appointment_id)

    patient_id = extract(appointment, "patient_id")
    doctor_id = extract(appointment, "doctor_id")
    slot_id = extract(appointment, "slot_id")

    if not all([patient_id, doctor_id, slot_id]):
        raise ApiError(
            503,
            "INVALID_SERVICE_RESPONSE",
            "Appointment service returned incomplete information"
        )

    # 2. Get patient information.
    patient = get_patient(patient_id)

    # 3. Get doctor information.
    doctor = get_doctor(doctor_id)

    # 4. Get slot information.
    slot = get_slot(slot_id)

    # 5. Get invoice only for confirmed appointments.
    invoice = None

    if notification_type == "CONFIRMED":
        invoice = get_invoice(appointment_id)

    # 6. Generate email and SMS.
    messages = generate_messages(
        appointment_id,
        notification_type,
        patient,
        doctor,
        slot,
        invoice
    )

    # 7. Print and save both notifications.
    save_notifications(
        appointment_id,
        patient_id,
        notification_type,
        messages
    )

    return jsonify({"logged": 2}), 201


# --------------------------------------------------
# GET /api/notifications?patient_id=3
# --------------------------------------------------

@app.get("/api/notifications")
def get_notifications():

    patient_id = parse_positive_int(
        request.args.get("patient_id"),
        "patient_id"
    )

    connection = get_db()
    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        sql = """
            SELECT
                notification_id,
                appointment_id,
                patient_id,
                channel,
                type,
                message,
                sent_at
            FROM notification_log
            WHERE patient_id = %s
            ORDER BY sent_at DESC, notification_id DESC
        """

        cursor.execute(sql, (patient_id,))
        notifications = [serialize_notification(n) for n in cursor.fetchall()]

        return jsonify(notifications), 200

    finally:
        if cursor:
            cursor.close()

        connection.close()


# --------------------------------------------------
# Run service
# --------------------------------------------------

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=config.PORT
    )



# Phase 3 TODO: delivery retry and reporting endpoints.
# Phase 3 TODO: remaining integration and reporting endpoints.
