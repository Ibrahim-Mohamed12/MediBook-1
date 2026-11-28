from datetime import date, datetime, timedelta
from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException
import config
from db import close_db, execute, query_all, query_one

app = Flask(__name__)
app.teardown_appcontext(close_db)

DOCTOR_COLUMNS = "doctor_id, name, specialty, consultation_fee, room"
SLOT_COLUMNS = "slot_id, doctor_id, slot_date, start_time, status"

# ---------------------------------------------------------------- helpers

def error(status, code, message):
    """The one error format from section 3 of the brief."""
    return jsonify({"error": {"code": code, "message": message}}), status


def fmt_time(value):
    """MySQL TIME arrives as timedelta -> 'HH:MM'."""
    if isinstance(value, timedelta):
        total = int(value.total_seconds())
        return "{:02d}:{:02d}".format(total // 3600, (total % 3600) // 60)
    return str(value)[:5]


def fmt_date(value):
    """MySQL DATE arrives as datetime.date -> 'YYYY-MM-DD'."""
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    return str(value)


def doctor_json(row):
    return {
        "doctor_id": row["doctor_id"],
        "name": row["name"],
        "specialty": row["specialty"],
        "consultation_fee": round(float(row["consultation_fee"]), 2),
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

# ---------------------------------------------------------------- endpoints

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"service": config.SERVICE_NAME, "status": "UP"})


@app.route("/api/doctors", methods=["GET"])
def list_doctors():
    specialty = (request.args.get("specialty") or "").strip()
    if specialty:
        rows = query_all(
            "SELECT " + DOCTOR_COLUMNS + " FROM doctors "
            "WHERE specialty = %s ORDER BY doctor_id",
            (specialty,),
        )
    else:
        rows = query_all(
            "SELECT " + DOCTOR_COLUMNS + " FROM doctors ORDER BY doctor_id"
        )
    return jsonify([doctor_json(row) for row in rows])


@app.route("/api/doctors/<int:doctor_id>", methods=["GET"])
def get_doctor(doctor_id):
    row = query_one(
        "SELECT " + DOCTOR_COLUMNS + " FROM doctors WHERE doctor_id = %s",
        (doctor_id,),
    )
    if row is None:
        return error(404, "NOT_FOUND", "Doctor {} not found".format(doctor_id))
    return jsonify(doctor_json(row))


@app.route("/api/doctors/<int:doctor_id>/slots", methods=["GET"])
def list_doctor_slots(doctor_id):
    doctor = query_one(
        "SELECT doctor_id FROM doctors WHERE doctor_id = %s", (doctor_id,)
    )
    if doctor is None:
        return error(404, "NOT_FOUND", "Doctor {} not found".format(doctor_id))

    sql = (
        "SELECT " + SLOT_COLUMNS + " FROM slots "
        "WHERE doctor_id = %s AND status = 'AVAILABLE'"
    )
    params = [doctor_id]

    date_arg = request.args.get("date")
    if date_arg:
        try:
            slot_date = datetime.strptime(date_arg, "%Y-%m-%d").date()
        except ValueError:
            return error(
                400, "VALIDATION_ERROR", "date must be in YYYY-MM-DD format"
            )
        sql += " AND slot_date = %s"
        params.append(slot_date)

    sql += " ORDER BY slot_date, start_time"
    rows = query_all(sql, tuple(params))
    return jsonify([slot_json(row) for row in rows])


@app.route("/api/slots/<int:slot_id>", methods=["GET"])
def get_slot(slot_id):
    row = query_one(
        "SELECT " + SLOT_COLUMNS + " FROM slots WHERE slot_id = %s",
        (slot_id,),
    )
    if row is None:
        return error(404, "NOT_FOUND", "Slot {} not found".format(slot_id))
    return jsonify(slot_json(row))


@app.route("/api/slots/<int:slot_id>/reserve", methods=["PUT"])
def reserve_slot(slot_id):
    # One statement decides the race: only an AVAILABLE slot can change.
    changed = execute(
        "UPDATE slots SET status = 'BOOKED' "
        "WHERE slot_id = %s AND status = 'AVAILABLE'",
        (slot_id,),
    )
    # Race condition: if no row changed, either the slot doesn't exist or it's already booked.
    if changed == 0:
        row = query_one(
            "SELECT status FROM slots WHERE slot_id = %s", (slot_id,)
        )
        if row is None:
            return error(404, "NOT_FOUND", "Slot {} not found".format(slot_id))
        return error(
            409,
            "SLOT_NOT_AVAILABLE",
            "Slot {} is already booked".format(slot_id),
        )
    row = query_one(
        "SELECT " + SLOT_COLUMNS + " FROM slots WHERE slot_id = %s",
        (slot_id,),
    )
    return jsonify(slot_json(row))


@app.route("/api/slots/<int:slot_id>/release", methods=["PUT"])
def release_slot(slot_id):
    changed = execute(
        "UPDATE slots SET status = 'AVAILABLE' "
        "WHERE slot_id = %s AND status = 'BOOKED'",
        (slot_id,),
    )
    if changed == 0:
        row = query_one(
            "SELECT status FROM slots WHERE slot_id = %s", (slot_id,)
        )
        if row is None:
            return error(404, "NOT_FOUND", "Slot {} not found".format(slot_id))
        return error(
            409, "INVALID_STATUS", "Slot {} is not booked".format(slot_id)
        )
    row = query_one(
        "SELECT " + SLOT_COLUMNS + " FROM slots WHERE slot_id = %s",
        (slot_id,),
    )
    return jsonify(slot_json(row))

# ---------------------------------------------------------------- error handlers

@app.errorhandler(404)
def handle_404(exc):
    return error(404, "NOT_FOUND", "Resource not found")


@app.errorhandler(Exception)
def handle_unexpected(exc):
    if isinstance(exc, HTTPException):
        return error(exc.code, exc.name.upper().replace(" ", "_"), exc.name)
    app.logger.exception("unexpected error")
    return error(500, "INTERNAL_ERROR", "Unexpected server error")

# ---------------------------------------------------------------- entry point

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=config.SERVICE_PORT, debug=config.DEBUG)
