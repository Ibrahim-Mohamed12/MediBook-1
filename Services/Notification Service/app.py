import requests
from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException

import config
from db import close_db, get_db, query_all

app = Flask(__name__)
app.teardown_appcontext(close_db)

TYPES = ("CONFIRMED", "CANCELLED", "COMPLETED", "RESCHEDULED")


# ---------------------------------------------------------------- errors
class ServiceError(Exception):
    """Raised anywhere; turned into the project's single error format."""

    def __init__(self, status, code, message):
        super().__init__(message)
        self.status, self.code, self.message = status, code, message


def error_response(status, code, message):
    return jsonify({"error": {"code": code, "message": message}}), status


@app.errorhandler(ServiceError)
def handle_service_error(e):
    return error_response(e.status, e.code, e.message)


@app.errorhandler(HTTPException)
def handle_http_error(e):
    # unknown URL / wrong method -> JSON, never Flask's HTML page
    if e.code == 404:
        return error_response(404, "NOT_FOUND", "Resource not found")
    if e.code == 405:
        return error_response(405, "VALIDATION_ERROR", "Method not allowed")
    return error_response(e.code or 400, "VALIDATION_ERROR", e.description)


@app.errorhandler(Exception)
def handle_unexpected(e):
    app.logger.exception(e)
    return error_response(500, "INTERNAL_ERROR", "Unexpected server error")


# ---------------------------------------------------------------- helpers
def is_positive_int(value):
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def fetch(url, what):
    """GET another service. Returns its JSON, or raises ServiceError.
    404 -> 404 NOT_FOUND; down / timeout / 5xx / bad reply -> 503."""
    try:
        resp = requests.get(url, timeout=config.REQUEST_TIMEOUT)
    except requests.exceptions.RequestException:
        raise ServiceError(503, "SERVICE_UNAVAILABLE", f"{what} service is unavailable")
    if resp.status_code == 404:
        raise ServiceError(404, "NOT_FOUND", f"{what} not found")
    if resp.status_code != 200:
        raise ServiceError(503, "SERVICE_UNAVAILABLE", f"{what} service returned an error")
    try:
        return resp.json()
    except ValueError:
        raise ServiceError(503, "SERVICE_UNAVAILABLE", f"{what} service sent an invalid reply")


def build_messages(ntype, appt_id, patient, doctor, slot, total):
    """Returns (email_subject, email_body, sms_text) for one notification."""
    clinic = config.CLINIC_NAME
    first = (patient["name"].split() or [patient["name"]])[0]
    when = f'{slot["slot_date"]} at {slot["start_time"]}'
    when_short = f'{slot["slot_date"]} {slot["start_time"]}'
    dr = doctor["name"]

    if ntype == "CONFIRMED":
        subject = f"[{clinic}] Appointment #{appt_id} confirmed"
        body = (f'Dear {first}, your appointment with {dr} is on {when}, '
                f'room {doctor["room"]}. Amount due: {total:.2f} EGP.')
        sms = f"{clinic}: Appt #{appt_id} confirmed {when_short}. Pay {total:.2f} EGP."
    elif ntype == "CANCELLED":
        subject = f"[{clinic}] Appointment #{appt_id} cancelled"
        body = (f'Dear {first}, your appointment #{appt_id} with {dr} on {when} '
                f'has been cancelled.')
        sms = f"{clinic}: Appt #{appt_id} cancelled."
    elif ntype == "COMPLETED":
        subject = f"[{clinic}] Appointment #{appt_id} completed"
        body = (f'Dear {first}, thank you for visiting {dr}. '
                f'Your appointment #{appt_id} is now marked as completed.')
        sms = f"{clinic}: Appt #{appt_id} completed. Thank you!"
    else:  # RESCHEDULED BONUS (Feature 2)
        subject = f"[{clinic}] Appointment #{appt_id} rescheduled"
        body = (f'Dear {first}, your appointment #{appt_id} with {dr} has been '
                f'moved to {when}, room {doctor["room"]}.')
        sms = f"{clinic}: Appt #{appt_id} rescheduled to {when_short}."
    return subject, body, sms


# ---------------------------------------------------------------- endpoints
@app.route("/health", methods=["GET"])
def health():
    return jsonify({"service": "notification", "status": "UP"})


@app.route("/api/notifications/send", methods=["POST"])
def send():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ServiceError(400, "VALIDATION_ERROR", "Body must be a JSON object")

    appt_id, ntype = data.get("appointment_id"), data.get("type")
    if not is_positive_int(appt_id):
        raise ServiceError(400, "VALIDATION_ERROR", "appointment_id must be a positive integer")
    if ntype not in TYPES:
        raise ServiceError(400, "VALIDATION_ERROR", f"type must be one of {', '.join(TYPES)}")

    # 1. appointment -> patient_id, doctor_id, slot_id
    appt = fetch(f"{config.APPOINTMENT_SERVICE_URL}/api/appointments/{appt_id}", "Appointment")
    # 2. patient -> name, email, phone
    patient = fetch(f'{config.PATIENT_SERVICE_URL}/api/patients/{appt["patient_id"]}', "Patient")
    # 3. doctor (name, room) and slot (date, time): two calls
    doctor = fetch(f'{config.DOCTOR_SERVICE_URL}/api/doctors/{appt["doctor_id"]}', "Doctor")
    slot = fetch(f'{config.DOCTOR_SERVICE_URL}/api/slots/{appt["slot_id"]}', "Slot")
    # 4. invoice total, CONFIRMED only
    total = None
    if ntype == "CONFIRMED":
        invoice = fetch(f"{config.BILLING_SERVICE_URL}/api/billing/invoices/{appt_id}", "Invoice")
        total = float(invoice["total"])

    subject, body, sms = build_messages(ntype, appt_id, patient, doctor, slot, total)

    # 5. "send" = print to the console, then log both rows in ONE transaction
    print(f"\nEMAIL TO: {patient['email']}\nSubject: {subject}\nBody: {body}", flush=True)
    print(f"SMS TO: {patient['phone']} | {sms}", flush=True)

    db = get_db()
    cur = db.cursor()
    try:
        cur.executemany(
            "INSERT INTO notification_log (appointment_id, patient_id, channel, type, message) "
            "VALUES (%s, %s, %s, %s, %s)",
            [(appt_id, appt["patient_id"], "EMAIL", ntype, f"Subject: {subject}\n{body}"),
             (appt_id, appt["patient_id"], "SMS", ntype, sms)])
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        cur.close()
    return jsonify({"logged": 2}), 201


@app.route("/api/notifications", methods=["GET"])
def list_notifications():
    raw = request.args.get("patient_id")
    if raw is None or not raw.isdigit() or int(raw) <= 0:
        raise ServiceError(400, "VALIDATION_ERROR", "patient_id is required and must be a positive integer")
    rows = query_all(
        "SELECT notification_id, appointment_id, patient_id, channel, type, message, sent_at "
        "FROM notification_log WHERE patient_id = %s "
        "ORDER BY sent_at DESC, notification_id DESC", (int(raw),))
    for r in rows:
        r["sent_at"] = r["sent_at"].strftime("%Y-%m-%d %H:%M:%S")
    return jsonify(rows)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=config.SERVICE_PORT, debug=config.DEBUG)

