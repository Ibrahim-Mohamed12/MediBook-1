import mysql.connector
from flask import Flask, jsonify
from werkzeug.exceptions import HTTPException

import config
from db import query_all

app = Flask(__name__)

PLAN_SELECT = (
    "SELECT plan_code, plan_name, coverage_percent, max_coverage FROM insurance_plans"
)


def plan_json(row):
    return {
        "plan_code": row["plan_code"],
        "plan_name": row["plan_name"],
        "coverage_percent": float(row["coverage_percent"]),
        "max_coverage": float(row["max_coverage"]),
    }


def error_body(code, message):
    return {"error": {"code": code, "message": message}}


@app.get("/health")
def health():
    return jsonify(service=config.SERVICE_NAME, status="UP")


@app.get("/api/billing/plans")
def list_plans():
    rows = query_all(PLAN_SELECT + " ORDER BY plan_code")
    return jsonify([plan_json(row) for row in rows])


@app.get("/api/billing/plans/<plan_code>")
def get_plan(plan_code):
    rows = query_all(PLAN_SELECT + " WHERE plan_code = %s", (plan_code,))
    if not rows:
        return jsonify(error_body("NOT_FOUND", f"Insurance plan {plan_code} not found")), 404
    return jsonify(plan_json(rows[0]))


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


if __name__ == "__main__":
    app.run(port=config.SERVICE_PORT)
