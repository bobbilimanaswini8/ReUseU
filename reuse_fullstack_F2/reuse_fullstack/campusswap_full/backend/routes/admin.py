from flask import Blueprint, request, session, jsonify
from db import get_db
from datetime import datetime

admin_bp = Blueprint("admin", __name__)


def success(data=None, msg="OK", code=200):
    return jsonify({"success": True,  "message": msg, "data": data}), code


def error(msg="Error", code=400):
    return jsonify({"success": False, "message": msg}), code


def require_admin():
    if session.get("role") != "admin":
        return error("Admin access required.", 401)
    return None

def to_dict(row):
    d = dict(row)
    for k in ("created_at", "updated_at", "resolved_at"):
        if k in d and isinstance(d[k], datetime):
            d[k] = d[k].isoformat()
    if "price" in d and d["price"] is not None:
        d["price"] = float(d["price"])
    return d


# ── GET dashboard summary ──────────────────────────────────────────────────────
@admin_bp.route("/summary", methods=["GET"])
def summary():
    guard = require_admin()
    if guard: return guard

    db     = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT COUNT(*) AS total FROM items")
    total = cursor.fetchone()["total"]

    cursor.execute("SELECT status, COUNT(*) AS cnt FROM items GROUP BY status")
    by_status = {r["status"]: r["cnt"] for r in cursor.fetchall()}

    cursor.execute("SELECT COUNT(DISTINCT seller) AS cnt FROM items")
    sellers = cursor.fetchone()["cnt"]

    cursor.execute("SELECT COUNT(*) AS cnt FROM notifications WHERE resolved = 0")
    pending_notifs = cursor.fetchone()["cnt"]

    cursor.close()
    return success({
        "total_listings":  total,
        "available":       by_status.get("available",    0),
        "sold":            by_status.get("sold",         0),
        "pending_sold":    by_status.get("pending-sold", 0),
        "unique_sellers":  sellers,
        "pending_notifs":  pending_notifs,
    })


# ── GET all listings ───────────────────────────────────────────────────────────
@admin_bp.route("/items", methods=["GET"])
def get_all_items():
    guard = require_admin()
    if guard: return guard

    q      = request.args.get("q",        "").strip()
    status = request.args.get("status",   "").strip()
    cat    = request.args.get("category", "").strip()

    db     = get_db()
    cursor = db.cursor(dictionary=True)

    sql    = "SELECT * FROM items WHERE 1=1"
    params = []

    if q:
        sql += " AND (name LIKE %s OR seller LIKE %s)"
        like = f"%{q}%"
        params += [like, like]
    if status:
        sql += " AND status = %s"
        params.append(status)
    if cat:
        sql += " AND category = %s"
        params.append(cat)

    sql += " ORDER BY created_at DESC"
    cursor.execute(sql, params)
    rows = cursor.fetchall()
    cursor.close()
    return success([to_dict(r) for r in rows])


# ── PUT admin edit any item ────────────────────────────────────────────────────
@admin_bp.route("/items/<int:item_id>", methods=["PUT"])
def admin_edit_item(item_id):
    guard = require_admin()
    if guard: return guard

    db     = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM items WHERE id = %s", (item_id,))
    item = cursor.fetchone()
    cursor.close()

    if not item:
        return error("Item not found.", 404)

    body    = request.get_json(silent=True) or {}
    name    = body.get("name",        item["name"])
    cat     = body.get("category",    item["category"])
    desc    = body.get("description", item["description"])
    price   = body.get("price",       float(item["price"]))
    cond    = body.get("condition",   item["cond"])
    status  = body.get("status",      item["status"])

    valid_statuses = ("available", "pending-sold", "sold")
    if status not in valid_statuses:
        return error(f"Status must be one of: {', '.join(valid_statuses)}")

    cursor = db.cursor()
    cursor.execute(
        "UPDATE items SET name=%s, category=%s, description=%s, price=%s, cond=%s, status=%s WHERE id=%s",
        (name, cat, desc, float(price), cond, status, item_id)
    )
    db.commit()
    cursor.close()
    return success(msg="Item updated by administrator.")


# ── DELETE item (admin only) ───────────────────────────────────────────────────
@admin_bp.route("/items/<int:item_id>", methods=["DELETE"])
def admin_delete_item(item_id):
    guard = require_admin()
    if guard: return guard

    db     = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM items WHERE id = %s", (item_id,))
    db.commit()
    affected = cursor.rowcount
    cursor.close()

    if not affected:
        return error("Item not found.", 404)
    return success(msg="Item permanently deleted.")


# ── GET all notifications ──────────────────────────────────────────────────────
@admin_bp.route("/notifications", methods=["GET"])
def get_notifications():
    guard = require_admin()
    if guard: return guard

    db     = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM notifications ORDER BY resolved ASC, created_at DESC")
    rows = cursor.fetchall()
    cursor.close()
    return success([to_dict(r) for r in rows])


# ── POST resolve notification (confirm or reject) ──────────────────────────────
@admin_bp.route("/notifications/<int:notif_id>/resolve", methods=["POST"])
def resolve_notification(notif_id):
    guard = require_admin()
    if guard: return guard

    body   = request.get_json(silent=True) or {}
    action = (body.get("action") or "").strip()

    if action not in ("confirmed", "rejected"):
        return error("Action must be 'confirmed' or 'rejected'.")

    db     = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM notifications WHERE id = %s", (notif_id,))
    notif = cursor.fetchone()
    cursor.close()

    if not notif:
        return error("Notification not found.", 404)
    if notif["resolved"]:
        return error("Notification already resolved.")

    cursor = db.cursor()
    cursor.execute(
        "UPDATE notifications SET resolved=1, resolved_as=%s, resolved_at=NOW() WHERE id=%s",
        (action, notif_id)
    )

    if action == "confirmed":
        cursor.execute("UPDATE items SET status='sold' WHERE id=%s", (notif["item_id"],))
    else:
        cursor.execute(
            "UPDATE items SET status='available' WHERE id=%s AND status='pending-sold'",
            (notif["item_id"],)
        )

    db.commit()
    cursor.close()
    msg = "Item confirmed as sold." if action == "confirmed" else "Notification rejected."
    return success(msg=msg)


# ── GET all users ──────────────────────────────────────────────────────────────
@admin_bp.route("/users", methods=["GET"])
def get_users():
    guard = require_admin()
    if guard: return guard

    db     = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("""
        SELECT
            u.roll_no,
            u.created_at,
            COUNT(i.id)                                          AS total_listed,
            SUM(i.status = 'sold')                               AS sold,
            SUM(i.status = 'available')                          AS available,
            SUM(i.status = 'pending-sold')                       AS pending
        FROM users u
        LEFT JOIN items i ON i.seller = u.roll_no
        GROUP BY u.roll_no, u.created_at
        ORDER BY total_listed DESC
    """)
    rows = cursor.fetchall()
    cursor.close()
    return success([to_dict(r) for r in rows])
