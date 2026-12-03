from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException
import config
from db import close_db, execute, query_all, query_one

app = Flask(__name__)
app.teardown_appcontext(close_db)


# One error format for the whole service (ground rule 3)
def error_response(status, code, message):
    return jsonify({"error": {"code": code, "message": message}}), status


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


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"service": "appointment", "status": "UP"})


if __name__ == "__main__":
    app.run(port=config.PORT, debug=True)
