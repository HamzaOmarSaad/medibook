"""Doctor and schedule service."""
from contextlib import contextmanager
from datetime import date
import re

from flask import Flask, jsonify, request

from common import ApiError, fmt_date, fmt_time, get_db, money, register_common
import config

app = Flask(__name__)
register_common(app)

DOCTOR_COLUMNS = "doctor_id, name, specialty, consultation_fee, room"
SLOT_COLUMNS = "slot_id, doctor_id, slot_date, start_time, status"


@contextmanager
def database_cursor():
    connection = get_db()
    cursor = connection.cursor(dictionary=True)
    try:
        yield connection, cursor
    finally:
        cursor.close()
        connection.close()


def doctor_json(row):
    return {
        "doctor_id": row["doctor_id"],
        "name": row["name"],
        "specialty": row["specialty"],
        "consultation_fee": money(row["consultation_fee"]),
        "room": row["room"],
    }


def slot_json(row):
    return {
        "slot_id": row["slot_id"],
        "doctor_id": row["doctor_id"],
        "slot_date": fmt_date(row["slot_date"]),
        "start_time": fmt_time(row["start_time"]),
        "status": row["status"],
    }


def get_slot(cursor, slot_id):
    cursor.execute(
        f"SELECT {SLOT_COLUMNS} FROM slots WHERE slot_id = %s",
        (slot_id,),
    )
    return cursor.fetchone()


@app.get("/api/doctors")
def list_doctors():
    specialty = request.args.get("specialty", "").strip()
    with database_cursor() as (_, cursor):
        if specialty:
            cursor.execute(
                f"SELECT {DOCTOR_COLUMNS} FROM doctors WHERE specialty = %s ORDER BY doctor_id",
                (specialty,),
            )
        else:
            cursor.execute(
                f"SELECT {DOCTOR_COLUMNS} FROM doctors ORDER BY doctor_id"
            )
        return jsonify([doctor_json(row) for row in cursor.fetchall()]), 200


@app.get("/api/doctors/<int:doctor_id>")
def get_doctor(doctor_id):
    with database_cursor() as (_, cursor):
        cursor.execute(
            f"SELECT {DOCTOR_COLUMNS} FROM doctors WHERE doctor_id = %s",
            (doctor_id,),
        )
        doctor = cursor.fetchone()
        if doctor is None:
            raise ApiError(404, "NOT_FOUND", f"Doctor {doctor_id} was not found")
        return jsonify(doctor_json(doctor)), 200


@app.get("/api/doctors/<int:doctor_id>/slots")
def list_available_slots(doctor_id):
    requested_date = request.args.get("date")
    if requested_date is not None:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", requested_date):
            raise ApiError(400, "VALIDATION_ERROR", "date must use YYYY-MM-DD")
        try:
            date.fromisoformat(requested_date)
        except ValueError as exc:
            raise ApiError(400, "VALIDATION_ERROR", "date must use YYYY-MM-DD") from exc

    with database_cursor() as (_, cursor):
        cursor.execute(
            "SELECT doctor_id FROM doctors WHERE doctor_id = %s",
            (doctor_id,),
        )
        if cursor.fetchone() is None:
            raise ApiError(404, "NOT_FOUND", f"Doctor {doctor_id} was not found")

        sql = (
            f"SELECT {SLOT_COLUMNS} FROM slots "
            "WHERE doctor_id = %s AND status = 'AVAILABLE'"
        )
        params = [doctor_id]
        if requested_date is not None:
            sql += " AND slot_date = %s"
            params.append(requested_date)
        sql += " ORDER BY slot_date, start_time"
        cursor.execute(sql, tuple(params))
        return jsonify([slot_json(row) for row in cursor.fetchall()]), 200


@app.get("/api/slots/<int:slot_id>")
def get_slot_by_id(slot_id):
    with database_cursor() as (_, cursor):
        slot = get_slot(cursor, slot_id)
        if slot is None:
            raise ApiError(404, "NOT_FOUND", f"Slot {slot_id} was not found")
        return jsonify(slot_json(slot)), 200


@app.put("/api/slots/<int:slot_id>/reserve")
def reserve_slot(slot_id):
    with database_cursor() as (connection, cursor):
        cursor.execute(
            "UPDATE slots SET status = 'BOOKED' "
            "WHERE slot_id = %s AND status = 'AVAILABLE'",
            (slot_id,),
        )
        if cursor.rowcount == 0:
            connection.rollback()
            slot = get_slot(cursor, slot_id)
            if slot is None:
                raise ApiError(404, "NOT_FOUND", f"Slot {slot_id} was not found")
            raise ApiError(409, "SLOT_NOT_AVAILABLE", f"Slot {slot_id} is already booked")

        connection.commit()
        slot = get_slot(cursor, slot_id)
        return jsonify(slot_json(slot)), 200


@app.put("/api/slots/<int:slot_id>/release")
def release_slot(slot_id):
    with database_cursor() as (connection, cursor):
        cursor.execute(
            "UPDATE slots SET status = 'AVAILABLE' "
            "WHERE slot_id = %s AND status = 'BOOKED'",
            (slot_id,),
        )
        if cursor.rowcount == 0:
            connection.rollback()
            slot = get_slot(cursor, slot_id)
            if slot is None:
                raise ApiError(404, "NOT_FOUND", f"Slot {slot_id} was not found")
            raise ApiError(409, "INVALID_STATUS", f"Slot {slot_id} is not booked")

        connection.commit()
        slot = get_slot(cursor, slot_id)
        return jsonify(slot_json(slot)), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=config.PORT)
