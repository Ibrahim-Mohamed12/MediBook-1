import re
from datetime import datetime

import requests
from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException

import config
from db import close_db, execute, get_db, query_all, query_one

app = Flask(__name__)
app.teardown_appcontext(close_db)

SELECT_APPT = ("SELECT appointment_id, patient_id, doctor_id, slot_id, reason, status, "
               "created_at, updated_at FROM appointments")


# ---------------------------------------------------------------- errors
class ServiceError(Exception):
    """Raise anywhere; it becomes the project's single error format."""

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


def parse_positive(raw, name):
    if raw is None or not raw.isdigit() or int(raw) <= 0:
        raise ServiceError(400, "VALIDATION_ERROR", f"{name} must be a positive integer")
    return int(raw)


def parse_date(raw):
    if raw is None or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", raw):
        raise ServiceError(400, "VALIDATION_ERROR", "date must be YYYY-MM-DD")
    try:
        datetime.strptime(raw, "%Y-%m-%d")
    except ValueError:
        raise ServiceError(400, "VALIDATION_ERROR", "date must be a real date, YYYY-MM-DD")
    return raw


def fmt(dt):
    return dt.strftime("%Y-%m-%d %H:%M:%S") if dt else None


def appt_json(row):
    return {
        "appointment_id": row["appointment_id"],
        "patient_id": row["patient_id"],
        "doctor_id": row["doctor_id"],
        "slot_id": row["slot_id"],
        "reason": row["reason"],
        "status": row["status"],
        "created_at": fmt(row["created_at"]),
        "updated_at": fmt(row["updated_at"]),
    }


def money(value):
    return round(float(value), 2) if value is not None else None


def best_effort(fn, *args):
    """Run an undo step. It must never hide the original error."""
    try:
        return fn(*args)
    except Exception:
        app.logger.exception("compensation step failed: %s%s", fn.__name__, args)
        return None


# --------------------------------------------------- calling other services
def call(method, url, what, payload=None):
    """One HTTP call, timeout=3. Down / timeout / 5xx -> 503. Any other
    status is returned so the caller can decide what it means."""
    try:
        resp = requests.request(method, url, json=payload, timeout=config.REQUEST_TIMEOUT)
    except requests.exceptions.RequestException:
        raise ServiceError(503, "SERVICE_UNAVAILABLE", f"{what} service is unavailable")
    if resp.status_code >= 500:
        raise ServiceError(503, "SERVICE_UNAVAILABLE", f"{what} service returned an error")
    return resp


def ok(resp):
    return 200 <= resp.status_code < 300


def body(resp):
    try:
        return resp.json()
    except ValueError:
        return None


def get_json_or_fail(url, what, not_found_message):
    """GET that must return a JSON object. 404 -> 404, anything else bad -> 503."""
    resp = call("GET", url, what)
    if resp.status_code == 404:
        raise ServiceError(404, "NOT_FOUND", not_found_message)
    data = body(resp)
    if resp.status_code != 200 or not isinstance(data, dict):
        raise ServiceError(503, "SERVICE_UNAVAILABLE", f"{what} service sent an unexpected reply")
    return data


def reserve_slot(slot_id):
    resp = call("PUT", f"{config.DOCTOR_SERVICE_URL}/api/slots/{slot_id}/reserve", "Doctor & Schedule")
    if ok(resp):
        return
    if resp.status_code == 409:
        raise ServiceError(409, "SLOT_NOT_AVAILABLE", f"Slot {slot_id} is already booked")
    if resp.status_code == 404:
        raise ServiceError(404, "NOT_FOUND", f"Slot {slot_id} not found")
    raise ServiceError(503, "SERVICE_UNAVAILABLE", "Doctor & Schedule service sent an unexpected reply")


def release_slot(slot_id):
    """True when the slot is free afterwards (200, or 409 = it already was)."""
    resp = call("PUT", f"{config.DOCTOR_SERVICE_URL}/api/slots/{slot_id}/release", "Doctor & Schedule")
    return ok(resp) or resp.status_code in (404, 409)


def notify(appointment_id, ntype):
    """Never raises: a failed notification must not fail the operation."""
    try:
        resp = requests.post(f"{config.NOTIFICATION_SERVICE_URL}/api/notifications/send",
                             json={"appointment_id": appointment_id, "type": ntype},
                             timeout=config.REQUEST_TIMEOUT)
        return resp.status_code == 201
    except requests.exceptions.RequestException:
        return False


# ---------------------------------------------------------------- own table
def load_appointment(appointment_id):
    row = query_one(f"{SELECT_APPT} WHERE appointment_id = %s", (appointment_id,))
    if row is None:
        raise ServiceError(404, "NOT_FOUND", f"Appointment {appointment_id} not found")
    return row


def insert_appointment(patient_id, doctor_id, slot_id, reason):
    db = get_db()
    cur = db.cursor()
    try:
        cur.execute("INSERT INTO appointments (patient_id, doctor_id, slot_id, reason, status) "
                    "VALUES (%s, %s, %s, %s, 'CONFIRMED')",
                    (patient_id, doctor_id, slot_id, reason))
        db.commit()
        return cur.lastrowid
    except Exception:
        db.rollback()
        raise
    finally:
        cur.close()


def set_status(appointment_id, new_status, expected_status=None):
    """Returns the number of rows changed. With expected_status the update is
    atomic: it only happens if the status is still what we think it is."""
    if expected_status is None:
        return execute("UPDATE appointments SET status = %s WHERE appointment_id = %s",
                       (new_status, appointment_id))
    return execute("UPDATE appointments SET status = %s "
                   "WHERE appointment_id = %s AND status = %s",
                   (new_status, appointment_id, expected_status))


def require_confirmed(appt, action):
    if appt["status"] != "CONFIRMED":
        raise ServiceError(409, "INVALID_STATUS",
                           f'Appointment {appt["appointment_id"]} is {appt["status"]}; '
                           f"only CONFIRMED appointments can be {action}")


# ---------------------------------------------------------------- endpoints
@app.route("/health", methods=["GET"])
def health():
    return jsonify({"service": "appointment", "status": "UP"})


@app.route("/api/appointments/book", methods=["POST"])
def book():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ServiceError(400, "VALIDATION_ERROR", "Body must be a JSON object")

    # 1. validate
    for field in ("patient_id", "doctor_id", "slot_id"):
        if not is_positive_int(data.get(field)):
            raise ServiceError(400, "VALIDATION_ERROR", f"{field} must be a positive integer")
    reason = data.get("reason")
    if not isinstance(reason, str):
        raise ServiceError(400, "VALIDATION_ERROR", "reason is required (a string)")
    if len(reason) > 255:
        raise ServiceError(400, "VALIDATION_ERROR", "reason must be at most 255 characters")
    patient_id, doctor_id, slot_id = data["patient_id"], data["doctor_id"], data["slot_id"]

    # 2. patient exists?
    get_json_or_fail(f"{config.PATIENT_SERVICE_URL}/api/patients/{patient_id}",
                     "Patient", f"Patient {patient_id} not found")
    # 3. slot exists and belongs to this doctor? (doctor info is needed for the reply)
    slot = get_json_or_fail(f"{config.DOCTOR_SERVICE_URL}/api/slots/{slot_id}",
                            "Doctor & Schedule", f"Slot {slot_id} not found")
    if slot.get("doctor_id") != doctor_id:
        raise ServiceError(400, "VALIDATION_ERROR",
                           f"Slot {slot_id} does not belong to doctor {doctor_id}")
    doctor = get_json_or_fail(f"{config.DOCTOR_SERVICE_URL}/api/doctors/{doctor_id}",
                              "Doctor & Schedule", f"Doctor {doctor_id} not found")

    # 4. reserve the slot (atomic in the Doctor service): 409 if already taken
    reserve_slot(slot_id)

    # 5. save the appointment; if that fails, give the slot back
    try:
        appointment_id = insert_appointment(patient_id, doctor_id, slot_id, reason)
    except Exception:
        best_effort(release_slot, slot_id)
        raise

    # 6. invoice; if that fails, undo everything (compensation) and answer 503
    try:
        resp = call("POST", f"{config.BILLING_SERVICE_URL}/api/billing/invoices", "Billing",
                    {"appointment_id": appointment_id, "patient_id": patient_id,
                     "doctor_id": doctor_id})
        invoice = body(resp)
        if resp.status_code != 201 or not isinstance(invoice, dict):
            raise ServiceError(503, "SERVICE_UNAVAILABLE", "Billing could not create the invoice")
    except Exception as e:
        if not isinstance(e, ServiceError):
            app.logger.exception(e)
        best_effort(release_slot, slot_id)
        best_effort(set_status, appointment_id, "CANCELLED")
        raise ServiceError(503, "SERVICE_UNAVAILABLE",
                           "Billing is unavailable, the booking was undone")

    # 7. notification; a failure here does NOT fail the booking
    sent = notify(appointment_id, "CONFIRMED")

    # 8. reply
    return jsonify({
        "appointment_id": appointment_id,
        "status": "CONFIRMED",
        "doctor": {"doctor_id": doctor_id, "name": doctor.get("name"), "room": doctor.get("room")},
        "slot": {"slot_id": slot_id, "slot_date": slot.get("slot_date"),
                 "start_time": slot.get("start_time")},
        "invoice": {"total": money(invoice.get("total")),
                    "insurance_covered": money(invoice.get("insurance_covered")),
                    "booking_fee": money(invoice.get("booking_fee"))},
        "notification": "SENT" if sent else "FAILED",
    }), 201


@app.route("/api/appointments/<int:appointment_id>", methods=["GET"])
def get_appointment(appointment_id):
    return jsonify(appt_json(load_appointment(appointment_id)))


@app.route("/api/appointments", methods=["GET"])
def list_appointments():
    # patient's history, newest first
    if "patient_id" in request.args:
        patient_id = parse_positive(request.args.get("patient_id"), "patient_id")
        rows = query_all(f"{SELECT_APPT} WHERE patient_id = %s "
                         "ORDER BY created_at DESC, appointment_id DESC", (patient_id,))
        return jsonify([appt_json(r) for r in rows])

    # F1 doctor dashboard: one doctor, one day
    if "doctor_id" in request.args:
        doctor_id = parse_positive(request.args.get("doctor_id"), "doctor_id")
        day = parse_date(request.args.get("date"))
        rows = query_all(f"{SELECT_APPT} WHERE doctor_id = %s ORDER BY appointment_id",
                         (doctor_id,))
        slots, names, result = {}, {}, []
        for r in rows:
            sid, pid = r["slot_id"], r["patient_id"]
            if sid not in slots:
                try:
                    slots[sid] = get_json_or_fail(f"{config.DOCTOR_SERVICE_URL}/api/slots/{sid}",
                                                  "Doctor & Schedule", "slot not found")
                except ServiceError as e:
                    if e.status != 404:
                        raise
                    slots[sid] = None
            slot = slots[sid]
            if slot is None or slot.get("slot_date") != day:
                continue
            if pid not in names:
                patient = get_json_or_fail(f"{config.PATIENT_SERVICE_URL}/api/patients/{pid}",
                                           "Patient", "patient not found")
                names[pid] = patient.get("name")
            item = appt_json(r)
            item.update({"patient_name": names[pid], "slot_date": slot.get("slot_date"),
                         "start_time": slot.get("start_time")})
            result.append(item)
        result.sort(key=lambda x: (x["start_time"] or "", x["appointment_id"]))
        return jsonify(result)

    raise ServiceError(400, "VALIDATION_ERROR",
                       "patient_id is required (or doctor_id and date for the doctor dashboard)")


@app.route("/api/appointments/<int:appointment_id>/cancel", methods=["PUT"])
def cancel(appointment_id):
    # 1. load + status check
    appt = load_appointment(appointment_id)
    require_confirmed(appt, "cancelled")
    slot_id = appt["slot_id"]

    # 2. CANCELLED (atomic: only if it is still CONFIRMED)
    if set_status(appointment_id, "CANCELLED", "CONFIRMED") == 0:
        raise ServiceError(409, "INVALID_STATUS", f"Appointment {appointment_id} is no longer CONFIRMED")

    # 3. free the slot; if the Doctor service is down, undo step 2
    try:
        if not release_slot(slot_id):
            raise ServiceError(503, "SERVICE_UNAVAILABLE", "Could not release the slot")
    except ServiceError:
        best_effort(set_status, appointment_id, "CONFIRMED")
        raise

    # 4. cancel the invoice; if Billing is down, put everything back
    try:
        resp = call("PUT", f"{config.BILLING_SERVICE_URL}/api/billing/invoices/{appointment_id}/cancel",
                    "Billing")
        # 404 (no invoice) and 409 (already cancelled) must not block a cancellation
        if not ok(resp) and resp.status_code not in (404, 409):
            raise ServiceError(503, "SERVICE_UNAVAILABLE", "Billing could not cancel the invoice")
    except ServiceError:
        best_effort(reserve_slot, slot_id)
        best_effort(set_status, appointment_id, "CONFIRMED")
        raise

    # 5. notification: failure does not matter
    notify(appointment_id, "CANCELLED")

    # 6. reply
    return jsonify(appt_json(load_appointment(appointment_id)))


@app.route("/api/appointments/<int:appointment_id>/complete", methods=["PUT"])
def complete(appointment_id):
    # 1. load + status check
    appt = load_appointment(appointment_id)
    require_confirmed(appt, "completed")

    # 2. COMPLETED (atomic)
    if set_status(appointment_id, "COMPLETED", "CONFIRMED") == 0:
        raise ServiceError(409, "INVALID_STATUS", f"Appointment {appointment_id} is no longer CONFIRMED")

    # 3. +1 completed visit (this is how a patient reaches the loyalty discount);
    #    if it fails, undo so the doctor can press the button again
    try:
        resp = call("PUT", f'{config.PATIENT_SERVICE_URL}/api/patients/{appt["patient_id"]}/visits', "Patient")
        if not ok(resp):
            raise ServiceError(503, "SERVICE_UNAVAILABLE", "Patient service could not record the visit")
    except ServiceError:
        best_effort(set_status, appointment_id, "CONFIRMED")
        raise

    # 4. notification: failure does not matter
    notify(appointment_id, "COMPLETED")

    # 5. reply
    return jsonify(appt_json(load_appointment(appointment_id)))


# Feature 2 (optional bonus): same doctor only
@app.route("/api/appointments/<int:appointment_id>/reschedule", methods=["PUT"])
def reschedule(appointment_id):
    data = request.get_json(silent=True)
    new_slot_id = data.get("new_slot_id") if isinstance(data, dict) else None
    if not is_positive_int(new_slot_id):
        raise ServiceError(400, "VALIDATION_ERROR", "new_slot_id must be a positive integer")

    appt = load_appointment(appointment_id)
    require_confirmed(appt, "rescheduled")
    old_slot_id = appt["slot_id"]
    if new_slot_id == old_slot_id:
        raise ServiceError(400, "VALIDATION_ERROR", "new_slot_id is the appointment's current slot")

    slot = get_json_or_fail(f"{config.DOCTOR_SERVICE_URL}/api/slots/{new_slot_id}",
                            "Doctor & Schedule", f"Slot {new_slot_id} not found")
    if slot.get("doctor_id") != appt["doctor_id"]:
        raise ServiceError(400, "VALIDATION_ERROR", "Rescheduling is only allowed with the same doctor")

    reserve_slot(new_slot_id)                      # new slot first (409 if taken)
    try:
        if not release_slot(old_slot_id):          # then free the old one
            raise ServiceError(503, "SERVICE_UNAVAILABLE", "Could not release the old slot")
    except ServiceError:
        best_effort(release_slot, new_slot_id)
        raise
    try:                                           # then point the appointment at the new slot
        changed = execute("UPDATE appointments SET slot_id = %s "
                          "WHERE appointment_id = %s AND status = 'CONFIRMED' AND slot_id = %s",
                          (new_slot_id, appointment_id, old_slot_id))
        if changed == 0:
            raise ServiceError(409, "INVALID_STATUS", "Appointment changed while rescheduling")
    except Exception:
        best_effort(reserve_slot, old_slot_id)
        best_effort(release_slot, new_slot_id)
        raise

    notify(appointment_id, "RESCHEDULED")          # invoice does not change
    return jsonify(appt_json(load_appointment(appointment_id)))


if __name__ == "__main__":
    # Notification calls this service back during /book, so the server MUST be
    # threaded (it is by default). Do not run it with threaded=False.
    app.run(port=config.PORT, debug=True, threaded=True)
