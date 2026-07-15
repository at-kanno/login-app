import os
import secrets
from typing import Any

from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask_cors import CORS

load_dotenv()

app = Flask(__name__)
CORS(app)

# Demo users until a database is added.
USERS: dict[str, str] = {
    "demo@example.com": "password123",
    "admin@example.com": "admin123",
}


@app.get("/")
def index() -> tuple[Any, int]:
    return jsonify({
        "message": "Login API server is running.",
        "endpoints": {
            "health": "GET /api/health",
            "login": "POST /api/login",
        },
    }), 200


@app.get("/api/health")
def health() -> tuple[Any, int]:
    return jsonify({"status": "ok"}), 200


@app.post("/api/login")
def login() -> tuple[Any, int]:
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password:
        return jsonify({"message": "Email and password are required."}), 400

    stored_password = USERS.get(email)
    if stored_password is None or stored_password != password:
        return jsonify({"message": "Invalid email or password."}), 401

    token = secrets.token_urlsafe(32)
    return jsonify({"token": token, "message": "Login successful."}), 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    debug = os.environ.get("FLASK_DEBUG", "1") == "1"
    app.run(host="0.0.0.0", port=port, debug=debug)
