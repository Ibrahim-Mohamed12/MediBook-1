from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

import mysql.connector
import requests
from flask import Flask, jsonify, request
from mysql.connector.errorcode import ER_DUP_ENTRY
from werkzeug.exceptions import HTTPException

import config
from db import connect, query_all

app = Flask(__name__)

PLAN_SELECT = (
    "SELECT plan_code, plan_name, coverage_percent, max_coverage FROM insurance_plans"
)
INVOICE_BY_APPOINTMENT = (
    "SELECT invoice_id, appointment_id, patient_id, consultation_fee, loyalty_discount, "
    "insurance_covered, booking_fee, total, status, created_at "
    "FROM invoices WHERE appointment_id = %s"
)
MONEY_FIELDS = ("consultation_fee", "loyalty_discount", "insurance_covered", "booking_fee", "total")
CENT = Decimal("0.01")


class BillingError(Exception):
    def __init__(self, status, code, message):
        super().__init__(message)
        self.status = status
        self.code = code


def plan_json(row):
    return {
        "plan_code": row["plan_code"],
        "plan_name": row["plan_name"],
        "coverage_percent": float(row["coverage_percent"]),
        "max_coverage": float(row["max_coverage"]),
    }


def error_body(code, message):
    return {"error": {"code": code, "message": message}}


def read_ids(*fields):
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        raise BillingError(400, "VALIDATION_ERROR", "A JSON object is required")
    ids = []
    for field in fields:
        value = body.get(field)
        if type(value) is not int or not 1 <= value <= 2147483647:
            raise BillingError(400, "VALIDATION_ERROR", f"{field} must be a positive integer")
        ids.append(value)
    return ids


def service_record(url, record_name, record_id):
    try:
        response = requests.get(url, timeout=3)
    except requests.RequestException as exc:
        raise BillingError(503, "SERVICE_UNAVAILABLE", f"{record_name} service is unavailable") from exc

    if response.status_code == 404:
        raise BillingError(404, "NOT_FOUND", f"{record_name} {record_id} not found")
    if response.status_code == 200:
        try:
            record = response.json()
        except ValueError:
            record = None
        if isinstance(record, dict):
            return record
    raise BillingError(503, "SERVICE_UNAVAILABLE", f"{record_name} service returned an invalid response")


def find_plan(plan_code):
    rows = query_all(PLAN_SELECT + " WHERE plan_code = %s", (plan_code,))
    if not rows:
        raise BillingError(404, "NOT_FOUND", f"Insurance plan {plan_code} not found")
    return rows[0]


def round_money(value):
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def money_json(values):
    return {
        **values,
        **{field: float(values[field]) for field in MONEY_FIELDS},
    }


def price_breakdown(patient_id, doctor_id):
    patient = service_record(f"{config.PATIENT_SERVICE_URL}/api/patients/{patient_id}", "Patient", patient_id)
    visits = patient.get("completed_visits")
    plan_code = patient.get("insurance_plan_code")
    if (
        type(visits) is not int or visits < 0 or "insurance_plan_code" not in patient
        or (plan_code is not None and (not isinstance(plan_code, str) or not plan_code))
    ):
        raise BillingError(503, "SERVICE_UNAVAILABLE", "Patient service returned invalid billing details")

    doctor = service_record(f"{config.DOCTOR_SERVICE_URL}/api/doctors/{doctor_id}", "Doctor", doctor_id)
    try:
        consultation_fee = Decimal(str(doctor["consultation_fee"]))
        if not consultation_fee.is_finite() or consultation_fee < 0:
            raise InvalidOperation
        consultation_fee = round_money(consultation_fee)
    except (KeyError, InvalidOperation) as exc:
        raise BillingError(503, "SERVICE_UNAVAILABLE", "Doctor service returned an invalid fee") from exc

    discount = Decimal("0.00")
    if visits >= config.LOYALTY_THRESHOLD:
        discount = round_money(consultation_fee * config.LOYALTY_RATE)

    after_discount = consultation_fee - discount
    covered = Decimal("0.00")
    if plan_code is not None:
        plan = find_plan(plan_code)
        covered = round_money(min(after_discount * plan["coverage_percent"] / 100, plan["max_coverage"]))
        plan_code = plan["plan_code"]

    return {
        "patient_id": patient_id,
        "doctor_id": doctor_id,
        "consultation_fee": consultation_fee,
        "loyalty_discount": discount,
        "insurance_plan": plan_code,
        "insurance_covered": covered,
        "booking_fee": config.BOOKING_FEE,
        "total": after_discount - covered + config.BOOKING_FEE,
    }


def invoice_json(row):
    return money_json({**row, "created_at": str(row["created_at"])})


@app.get("/health")
def health():
    return jsonify(service=config.SERVICE_NAME, status="UP")


@app.get("/api/billing/plans/<plan_code>")
def get_plan(plan_code):
    return jsonify(plan_json(find_plan(plan_code)))


@app.post("/api/billing/quote")
def quote():
    patient_id, doctor_id = read_ids("patient_id", "doctor_id")
    return jsonify(money_json(price_breakdown(patient_id, doctor_id)))


@app.post("/api/billing/invoices")
def create_invoice():
    appointment_id, patient_id, doctor_id = read_ids("appointment_id", "patient_id", "doctor_id")
    duplicate = BillingError(409, "INVOICE_EXISTS", f"Appointment {appointment_id} already has an invoice")
    if query_all(INVOICE_BY_APPOINTMENT, (appointment_id,)):
        raise duplicate
    price = price_breakdown(patient_id, doctor_id)
    try:
        with connect() as connection:
            with connection.cursor(dictionary=True) as cursor:
                cursor.execute(
                    "INSERT INTO invoices (appointment_id, patient_id, consultation_fee, "
                    "loyalty_discount, insurance_covered, booking_fee, total) "
                    "VALUES (%s, %s, %s, %s, %s, %s, %s)",
                    (appointment_id, patient_id, *(price[field] for field in MONEY_FIELDS)),
                )
                cursor.execute(INVOICE_BY_APPOINTMENT, (appointment_id,))
                invoice = invoice_json(cursor.fetchone())
            connection.commit()
    except mysql.connector.IntegrityError as exc:
        if exc.errno == ER_DUP_ENTRY:
            raise duplicate from exc
        raise
    return jsonify({**invoice, "doctor_id": doctor_id, "insurance_plan": price["insurance_plan"]}), 201


@app.get("/api/billing/invoices/<int:appointment_id>")
def get_invoice(appointment_id):
    rows = query_all(INVOICE_BY_APPOINTMENT, (appointment_id,))
    if not rows:
        raise BillingError(404, "NOT_FOUND", f"No invoice for appointment {appointment_id}")
    return jsonify(invoice_json(rows[0]))


@app.put("/api/billing/invoices/<int:appointment_id>/cancel")
def cancel_invoice(appointment_id):
    with connect() as connection:
        with connection.cursor(dictionary=True) as cursor:
            cursor.execute(
                "UPDATE invoices SET status = 'CANCELLED' WHERE appointment_id = %s AND status = 'ISSUED'",
                (appointment_id,),
            )
            updated = cursor.rowcount == 1
            cursor.execute(INVOICE_BY_APPOINTMENT, (appointment_id,))
            row = cursor.fetchone()
            if row is None:
                raise BillingError(404, "NOT_FOUND", f"No invoice for appointment {appointment_id}")
            if not updated:
                raise BillingError(409, "INVALID_STATUS", f"Invoice for appointment {appointment_id} is already cancelled")
            invoice = invoice_json(row)
        connection.commit()
    return jsonify(invoice)


@app.errorhandler(BillingError)
def handle_billing_error(exc):
    return jsonify(error_body(exc.code, str(exc))), exc.status


@app.errorhandler(mysql.connector.Error)
def handle_database_error(exc):
    app.logger.exception("Billing database operation failed")
    return jsonify(error_body("SERVICE_UNAVAILABLE", "Billing database is unavailable")), 503


@app.errorhandler(HTTPException)
def handle_http_error(exc):
    code = exc.name.upper().replace(" ", "_")
    response = exc.get_response()
    response.set_data(app.json.dumps(error_body(code, exc.name)))
    response.content_type = "application/json"
    return response


@app.errorhandler(Exception)
def handle_unexpected_error(exc):
    app.logger.exception("Unexpected billing error")
    return jsonify(error_body("INTERNAL_ERROR", "Unexpected billing error")), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=config.SERVICE_PORT, debug=config.DEBUG)
