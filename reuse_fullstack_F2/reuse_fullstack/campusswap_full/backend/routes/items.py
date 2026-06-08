# from email.mime import image
from email.mime import image
from fileinput import filename
import os

from flask import Blueprint, request, session, jsonify
from db import get_db
from datetime import datetime


items_bp = Blueprint("items", __name__)


def success(data=None, msg="OK", code=200):
    return jsonify({"success": True,  "message": msg, "data": data}), code


def error(msg="Error", code=400):
    return jsonify({"success": False, "message": msg}), code


def require_student():
    if session.get("role") != "student":
        return error("Authentication required.", 401)
    return None


def item_to_dict(row):
    d = dict(row)
    for k in ("created_at", "updated_at"):
        if k in d and isinstance(d[k], datetime):
            d[k] = d[k].isoformat()
    if "price" in d:
        d["price"] = float(d["price"])
    return d


VALID_CATEGORIES = [
    "Textbooks", "Lab Equipment", "Calculators",
    "Notes & Study Material", "Stationery", "Electronics",
    "Lab Aprons & Safety Gear", "Other"
]
VALID_CONDITIONS = ["New", "Good", "Fair"]


# ── GET all available items (for buyers) ───────────────────────────────────────
@items_bp.route("/", methods=["GET"])
def get_items():
    guard = require_student()
    if guard: return guard

    roll_no = session["roll_no"]
    q       = request.args.get("q", "").strip()
    cat     = request.args.get("category", "").strip()
    cond    = request.args.get("condition", "").strip()
    sort    = request.args.get("sort", "newest")

    db     = get_db()
    cursor = db.cursor(dictionary=True)

    # sql    = "SELECT * FROM items WHERE status = 'available' AND seller != %s"
    sql = """
SELECT id, name, category, description, price, cond, contact, seller, status, created_at, image
FROM items
WHERE status = 'available' AND seller != %s
"""
    params = [roll_no]

    if q:
        sql += " AND (name LIKE %s OR description LIKE %s OR category LIKE %s)"
        like = f"%{q}%"
        params += [like, like, like]
    if cat:
        sql += " AND category = %s"
        params.append(cat)
    if cond:
        sql += " AND cond = %s"
        params.append(cond)

    order_map = {
        "newest":     "created_at DESC",
        "price-asc":  "price ASC",
        "price-desc": "price DESC",
    }
    sql += f" ORDER BY {order_map.get(sort, 'created_at DESC')}"

    cursor.execute(sql, params)
    rows = cursor.fetchall()
    cursor.close()
    return success([item_to_dict(r) for r in rows])


# ── GET my listings (for seller) ──────────────────────────────────────────────
@items_bp.route("/mine", methods=["GET"])
def get_my_items():
    guard = require_student()
    if guard: return guard

    roll_no = session["roll_no"]
    db      = get_db()
    cursor  = db.cursor(dictionary=True)
    # cursor.execute("SELECT * FROM items WHERE seller = %s ORDER BY created_at DESC", (roll_no,))
    cursor.execute("""
SELECT id, name, category, description, price, cond, contact, seller, status, created_at, image
FROM items
WHERE seller = %s
ORDER BY created_at DESC
""", (roll_no,))
    rows = cursor.fetchall()
    cursor.close()
    return success([item_to_dict(r) for r in rows])


# ── POST add new item ──────────────────────────────────────────────────────────
@items_bp.route("/", methods=["POST"])
def add_item():
    guard = require_student()
    if guard: return guard
    from werkzeug.utils import secure_filename
    import os

    UPLOAD_FOLDER =  "uploads"
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    image = request.files.get("image")
    if image and image.filename != "":
        filename = secure_filename(image.filename)
        image.save(os.path.join(UPLOAD_FOLDER, filename))
    else:
        filename = None   # 🔥 IMPORTANT FIX
    #filename = None

    #if image:
     #   filename = secure_filename(image.filename)
       # image.save(os.path.join(UPLOAD_FOLDER, filename))
    # body    = request.get_json(silent=True) or {}
    # name    = (body.get("name")        or "").strip()
    # cat     = (body.get("category")    or "").strip()
    # desc    = (body.get("description") or "").strip()
    # price   =  body.get("price")
    # cond    = (body.get("condition")   or "").strip()
    # contact = (body.get("contact")     or "").strip()
    name    = (request.form.get("name")        or "").strip()
    cat     = (request.form.get("category")    or "").strip()
    desc    = (request.form.get("description") or "").strip()
    price   =  request.form.get("price")
    cond    = (request.form.get("condition")   or "").strip()
    contact = (request.form.get("contact")     or "").strip()
    if not all([name, cat, desc, price is not None, cond, contact]):
        return error("All fields are required.")
    if cat not in VALID_CATEGORIES:
        return error("Invalid category.")
    if cond not in VALID_CONDITIONS:
        return error("Invalid condition.")
    try:
        price = float(price)
        if price < 0: raise ValueError()
    except (ValueError, TypeError):
        return error("Price must be a non-negative number.")

    roll_no = session["roll_no"]
    db      = get_db()
    cursor  = db.cursor()
    cursor.execute(
        "INSERT INTO items (name, category, description, price, cond, contact, seller,image) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
        (name, cat, desc, price, cond, contact, roll_no,filename)
    )
    db.commit()
    new_id = cursor.lastrowid
    cursor.close()

    # Fetch the newly created item
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM items WHERE id = %s", (new_id,))
    item = cursor.fetchone()
    cursor.close()
    return success(item_to_dict(item), "Item listed successfully.", 201)
print("CALLED")

# ── PUT edit item (owner only, not if sold) ────────────────────────────────────
@items_bp.route("/<int:item_id>", methods=["PUT"])
def edit_item(item_id):
    guard = require_student()
    if guard: return guard

    roll_no = session["roll_no"]
    db      = get_db()
    cursor  = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM items WHERE id = %s", (item_id,))
    item = cursor.fetchone()
    cursor.close()

    if not item:
        return error("Item not found.", 404)
    if item["seller"] != roll_no:
        return error("You can only edit your own listings.", 403)
    if item["status"] == "sold":
        return error("Sold items cannot be edited.", 403)

    body    = request.get_json(silent=True) or {}
    name    = (body.get("name")        or item["name"]).strip()
    cat     = (body.get("category")    or item["category"]).strip()
    desc    = (body.get("description") or item["description"]).strip()
    price   =  body.get("price",         float(item["price"]))
    cond    = (body.get("condition")   or item["cond"]).strip()
    contact = (body.get("contact")     or item["contact"]).strip()

    if cat not in VALID_CATEGORIES:
        return error("Invalid category.")
    if cond not in VALID_CONDITIONS:
        return error("Invalid condition.")
    try:
        price = float(price)
        if price < 0: raise ValueError()
    except (ValueError, TypeError):
        return error("Invalid price.")

    cursor = db.cursor()
    cursor.execute(
        "UPDATE items SET name=%s, category=%s, description=%s, price=%s, cond=%s, contact=%s WHERE id=%s",
        (name, cat, desc, price, cond, contact, item_id)
    )
    db.commit()
    cursor.close()
    return success(msg="Item updated successfully.")


# ── POST notify admin that item is sold ───────────────────────────────────────
@items_bp.route("/<int:item_id>/notify-sold", methods=["POST"])
def notify_sold(item_id):
    guard = require_student()
    if guard: return guard

    roll_no = session["roll_no"]
    db      = get_db()
    cursor  = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM items WHERE id = %s", (item_id,))
    item = cursor.fetchone()
    cursor.close()

    if not item:
        return error("Item not found.", 404)
    if item["seller"] != roll_no:
        return error("You can only notify for your own items.", 403)
    if item["status"] != "available":
        return error("Item is not in available status.")

    cursor = db.cursor()
    cursor.execute("UPDATE items SET status = 'pending-sold' WHERE id = %s", (item_id,))
    cursor.execute(
        "INSERT INTO notifications (item_id, item_name, seller) VALUES (%s, %s, %s)",
        (item_id, item["name"], roll_no)
    )
    db.commit()
    cursor.close()
    return success(msg="Administrator notified. Awaiting confirmation.")


# ── GET marketplace stats ──────────────────────────────────────────────────────
@items_bp.route("/stats", methods=["GET"])
def stats():
    guard = require_student()
    if guard: return guard

    roll_no = session["roll_no"]
    db      = get_db()
    cursor  = db.cursor(dictionary=True)

    cursor.execute("SELECT COUNT(*) AS cnt, MIN(price) AS min_price FROM items WHERE status='available' AND seller != %s", (roll_no,))
    row = cursor.fetchone()
    cursor.execute("SELECT COUNT(DISTINCT seller) AS sellers FROM items WHERE status='available' AND seller != %s", (roll_no,))
    sellers = cursor.fetchone()
    cursor.close()

    return success({
        "total_available": row["cnt"],
        "min_price":       float(row["min_price"]) if row["min_price"] else 0,
        "active_sellers":  sellers["sellers"]
    })
