import re
from flask import Blueprint, request, session, jsonify, current_app
from db import get_db

auth_bp = Blueprint("auth", __name__)


def is_alphanumeric(s):
    return bool(re.match(r"^[a-zA-Z0-9]+$", s))


def success(data=None, msg="OK", code=200):
    return jsonify({"success": True,  "message": msg, "data": data}), code


def error(msg="Error", code=400):
    return jsonify({"success": False, "message": msg}), code


# ── Student Login ──────────────────────────────────────────────────────────────
@auth_bp.route("/student-login", methods=["POST"])
def student_login():
    body    = request.get_json(silent=True) or {}
    roll_no = (body.get("roll_no") or "").strip().upper()
    password = (body.get("password") or "").strip().upper()

    if not roll_no or not password:
        return error("Roll number and password are required.")

    if not is_alphanumeric(roll_no):
        return error("Roll number must be alphanumeric (letters and numbers only).")

    if roll_no != password:
        return error("Password must match your roll number exactly.")

    # Auto-register student on first login
    db     = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT id FROM users WHERE roll_no = %s", (roll_no,))
    user = cursor.fetchone()

    if not user:
        cursor.execute("INSERT INTO users (roll_no) VALUES (%s)", (roll_no,))
        db.commit()

    cursor.close()

    session.clear()
    session["role"]    = "student"
    session["roll_no"] = roll_no
    session.permanent  = True

    return success({"roll_no": roll_no, "role": "student"}, "Login successful.")


# ── Admin Login ────────────────────────────────────────────────────────────────
@auth_bp.route("/admin-login", methods=["POST"])
def admin_login():
    body     = request.get_json(silent=True) or {}
    username = (body.get("username") or "").strip()
    password = (body.get("password") or "").strip()

    cfg = current_app.config
    if username == cfg["ADMIN_USERNAME"] and password == cfg["ADMIN_PASSWORD"]:
        session.clear()
        session["role"]    = "admin"
        session["roll_no"] = "ADMIN"
        session.permanent  = True
        return success({"role": "admin"}, "Admin login successful.")

    return error("Invalid administrator credentials.", 401)


# ── Logout ─────────────────────────────────────────────────────────────────────
@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return success(msg="Logged out successfully.")


# ── Session check ──────────────────────────────────────────────────────────────
@auth_bp.route("/me", methods=["GET"])
def me():
    if "role" not in session:
        return error("Not authenticated.", 401)
    return success({"role": session["role"], "roll_no": session["roll_no"]})
