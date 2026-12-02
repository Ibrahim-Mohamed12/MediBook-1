import requests
from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException
from werkzeug.security import check_password_hash, generate_password_hash

import config
from db import close_db, execute, query_all, query_one

app = Flask(__name__)
app.teardown_appcontext(close_db)

# ---------------------------------------------------------------- helpers

def error(status, code, message):
    return jsonify({"error": {"code": code, "message": message}}), status


def patient_json(row):
    return {
        "patient_id":          row["patient_id"],
        "name":                row["name"],
        "email":               row["email"],
        "phone":               row["phone"],
        "insurance_plan_code": row["insurance_plan_code"],
        "completed_visits":    row["completed_visits"],
        "created_at":          str(row["created_at"]),
    }


def call_service(method, url, **kwargs):
    """
    Thin wrapper around requests so every inter-service call uses timeout=3
    and raises a consistent exception when the service is down.
    Returns (response_or_None, error_response_or_None).
    """
    try:
        resp = requests.request(method, url, timeout=3, **kwargs)
        return resp, None
    except requests.exceptions.RequestException:
        return None, error(503, "SERVICE_UNAVAILABLE",
                           "A dependent service is unavailable")


def validate_registration(data):
    """
    Validate registration fields per the brief.
    Returns an error message string, or None if everything is fine.
    """
    name     = (data.get("name")     or "").strip()
    email    = (data.get("email")    or "").strip()
    phone    = (data.get("phone")    or "").strip()
    password = (data.get("password") or "").strip()

    if not name:
        return "name is required"
    if "@" not in email:
        return "email must contain @"
    if len(phone) != 11 or not phone.startswith("01") or not phone.isdigit():
        return "phone must be 11 digits starting with 01"
    if len(password) < 6:
        return "password must be at least 6 characters"
    return None


# ---------------------------------------------------------------- health

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"service": config.SERVICE_NAME, "status": "UP"})


# ---------------------------------------------------------------- register

@app.route("/api/patients/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}

    # --- validate fields ---
    msg = validate_registration(data)
    if msg:
        return error(400, "VALIDATION_ERROR", msg)

    name                = data["name"].strip()
    email               = data["email"].strip()
    phone               = data["phone"].strip()
    password            = data["password"].strip()
    insurance_plan_code = (data.get("insurance_plan_code") or "").strip() or None

    # --- if insurance plan given, verify it exists via Billing Service ---
    if insurance_plan_code:
        url = "{}/api/billing/plans/{}".format(
            config.BILLING_SERVICE_URL, insurance_plan_code
        )
        resp, svc_err = call_service("GET", url)
        if svc_err:
            return svc_err
        if resp.status_code == 404:
            return error(400, "VALIDATION_ERROR",
                         "Insurance plan '{}' not found".format(insurance_plan_code))
        if not resp.ok:
            return error(503, "SERVICE_UNAVAILABLE",
                         "Billing service returned an unexpected error")

    # --- check for duplicate email ---
    existing = query_one(
        "SELECT patient_id FROM patients WHERE email = %s", (email,)
    )
    if existing:
        return error(409, "EMAIL_EXISTS",
                     "A patient with email '{}' already exists".format(email))

    # --- insert ---
    password_hash = generate_password_hash(password)
    execute(
        "INSERT INTO patients (name, email, phone, password_hash, insurance_plan_code) "
        "VALUES (%s, %s, %s, %s, %s)",
        (name, email, phone, password_hash, insurance_plan_code),
    )

    row = query_one(
        "SELECT patient_id, name, email, phone, insurance_plan_code, "
        "completed_visits, created_at FROM patients WHERE email = %s",
        (email,),
    )
    return jsonify(patient_json(row)), 201


# ---------------------------------------------------------------- login

@app.route("/api/patients/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}

    email    = (data.get("email")    or "").strip()
    password = (data.get("password") or "").strip()

    if not email or not password:
        return error(400, "VALIDATION_ERROR", "email and password are required")

    row = query_one(
        "SELECT patient_id, name, password_hash FROM patients WHERE email = %s",
        (email,),
    )
    if row is None or not check_password_hash(row["password_hash"], password):
        return error(401, "INVALID_CREDENTIALS", "Invalid email or password")

    return jsonify({"patient_id": row["patient_id"], "name": row["name"]})


# ---------------------------------------------------------------- get profile

@app.route("/api/patients/<int:patient_id>", methods=["GET"])
def get_patient(patient_id):
    row = query_one(
        "SELECT patient_id, name, email, phone, insurance_plan_code, "
        "completed_visits, created_at FROM patients WHERE patient_id = %s",
        (patient_id,),
    )
    if row is None:
        return error(404, "NOT_FOUND", "Patient {} not found".format(patient_id))
    return jsonify(patient_json(row))


# ---------------------------------------------------------------- increment visits

@app.route("/api/patients/<int:patient_id>/visits", methods=["PUT"])
def increment_visits(patient_id):
    """Called by the Appointment Service when a visit is completed."""
    changed = execute(
        "UPDATE patients SET completed_visits = completed_visits + 1 "
        "WHERE patient_id = %s",
        (patient_id,),
    )
    if changed == 0:
        return error(404, "NOT_FOUND", "Patient {} not found".format(patient_id))
    row = query_one(
        "SELECT patient_id, name, email, phone, insurance_plan_code, "
        "completed_visits, created_at FROM patients WHERE patient_id = %s",
        (patient_id,),
    )
    return jsonify(patient_json(row))


# ---------------------------------------------------------------- patient appointments

# @app.route("/api/patients/<int:patient_id>/appointments", methods=["GET"])
# def get_patient_appointments(patient_id):
#     """
#     Returns the patient profile + their appointment list by calling
#     the Appointment Service.
#     """
#     row = query_one(
#         "SELECT patient_id, name, email, phone, insurance_plan_code, "
#         "completed_visits, created_at FROM patients WHERE patient_id = %s",
#         (patient_id,),
#     )
#     if row is None:
#         return error(404, "NOT_FOUND", "Patient {} not found".format(patient_id))

#     url = "{}/api/appointments?patient_id={}".format(
#         config.APPOINTMENT_SERVICE_URL, patient_id
#     )
#     resp, svc_err = call_service("GET", url)
#     if svc_err:
#         return svc_err
#     if not resp.ok:
#         return error(503, "SERVICE_UNAVAILABLE",
#                      "Appointment service returned an unexpected error")

#     profile = patient_json(row)
#     profile["appointments"] = resp.json()
#     return jsonify(profile)


# ---------------------------------------------------------------- global error handlers

@app.errorhandler(404)
def handle_404(exc):
    return error(404, "NOT_FOUND", "Resource not found")


@app.errorhandler(405)
def handle_405(exc):
    return error(405, "METHOD_NOT_ALLOWED", "Method not allowed")


@app.errorhandler(Exception)
def handle_unexpected(exc):
    if isinstance(exc, HTTPException):
        return error(exc.code, exc.name.upper().replace(" ", "_"), exc.name)
    app.logger.exception("unexpected error")
    return error(500, "INTERNAL_ERROR", "Unexpected server error")


# ---------------------------------------------------------------- entry point

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=config.SERVICE_PORT, debug=config.DEBUG)
