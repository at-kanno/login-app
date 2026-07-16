import os
import secrets
from typing import Any

from flask import Blueprint, jsonify, request

from menu_service import build_main_menu
from exercise_service import process_exercise, start_exam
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


@api_module.get("/api/main-menu")
def main_menu() -> tuple[Any, int]:
    user_id = request.args.get("user_id", type=int)
    if not user_id:
        return jsonify({"message": "user_id is required."}), 400

    status = getStatus(user_id)
    if status is False:
        return jsonify({"message": "User not found."}), 404

    return jsonify(build_main_menu(user_id)), 200


@api_module.post("/api/logout")
def logout() -> tuple[Any, int]:
    data = request.get_json(silent=True) or {}
    user_id = data.get("user_id")
    if not user_id:
        return jsonify({"message": "user_id is required."}), 400

    setStage(int(user_id), 0)
    return jsonify({"message": "Logged out."}), 200


@api_module.post("/api/exam/start")
def exam_start() -> tuple[Any, int]:
    data = request.get_json(silent=True) or {}
    user_id = data.get("user_id")
    category = data.get("category")

    if not user_id or category is None:
        return jsonify({"message": "user_id and category are required."}), 400

    try:
        payload = start_exam(int(user_id), int(category))
    except PermissionError as exc:
        return jsonify({"message": str(exc)}), 403
    except ValueError as exc:
        return jsonify({"message": str(exc)}), 400
    except Exception:
        return jsonify({"message": "Failed to start exam."}), 500

    return jsonify(payload), 200


@api_module.post("/api/exam/action")
def exam_action() -> tuple[Any, int]:
    data = request.get_json(silent=True) or {}
    if not data.get("user_id") or not data.get("exam_id"):
        return jsonify({"message": "user_id and exam_id are required."}), 400

    try:
        payload = process_exercise(data)
    except PermissionError as exc:
        return jsonify({"message": str(exc)}), 403
    except Exception:
        return jsonify({"message": "Failed to process exam action."}), 500

    return jsonify(payload), 200
