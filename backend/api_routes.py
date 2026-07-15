import os
import secrets
from typing import Any

from flask import Blueprint, jsonify, request

from users import check_login, checkPeriod, getStatus, setStage

api_module = Blueprint("api", __name__)


@api_module.get("/api/health")
def health() -> tuple[Any, int]:
    return jsonify({"status": "ok"}), 200


@api_module.post("/api/login")
def login() -> tuple[Any, int]:
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email:
        return jsonify({"message": "Email is required."}), 400
    if not password:
        return jsonify({"message": "Password is required."}), 400

    user_id = check_login(email, password)
    if user_id is False:
        return jsonify({"message": "Invalid email or password."}), 401

    period = checkPeriod(user_id)
    if period == 99:
        return jsonify({"message": "Your access period has not started yet."}), 403
    if period == 101:
        return jsonify({"message": "Your access period has expired."}), 403

    setStage(user_id, 1)
    status = getStatus(user_id)
    token = secrets.token_urlsafe(32)

    return jsonify({
        "token": token,
        "user_id": user_id,
        "status": status,
        "message": "Login successful.",
    }), 200
