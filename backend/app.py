import json, os, sqlite3
from flask import Flask, jsonify, request

app = Flask(__name__)
DB = os.environ.get("DB_PATH", "shop.db")

def db():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c

def init_db():
    with db() as c:
        c.execute("CREATE TABLE IF NOT EXISTS products (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, category TEXT, price INTEGER, rating REAL)")
        c.execute("CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY AUTOINCREMENT, customer_name TEXT, phone TEXT, address TEXT, items_json TEXT, total INTEGER)")
        if c.execute("SELECT COUNT(*) FROM products").fetchone()[0] == 0:
            c.executemany("INSERT INTO products (title,category,price,rating) VALUES (?,?,?,?)", [
                ("Wireless Earbuds", "Electronics", 1299, 4.3),
                ("Cotton Oversized Tee", "Fashion", 599, 4.1),
                ("Stainless Steel Bottle", "Home", 449, 4.5),
                ("USB-C Fast Charger", "Electronics", 799, 4.2),
  ("Smart Watch", "Electronics", 1999, 4.4),
            ])

@app.after_request
def cors(r):
    r.headers["Access-Control-Allow-Origin"] = "*"
    r.headers["Access-Control-Allow-Headers"] = "Content-Type"
    r.headers["Access-Control-Allow-Methods"] = "GET,POST,OPTIONS"
    return r

@app.route("/api/products")
def prods():
    with db() as c:
        return jsonify([dict(x) for x in c.execute("SELECT * FROM products").fetchall()])

@app.route("/api/orders", methods=["GET","POST","OPTIONS"])
def ords():
    if request.method == "OPTIONS": return "", 204
    if request.method == "GET":
        with db() as c:
            return jsonify([dict(x) for x in c.execute("SELECT * FROM orders ORDER BY id DESC").fetchall()])
    d = request.get_json(silent=True) or {}
    name = (d.get("customer_name") or "").strip()
    phone = (d.get("phone") or "").strip()
    address = (d.get("address") or "").strip()
    items = d.get("items") or []
    if not name or not phone or not address or not items:
        return jsonify({"error": "Missing order details"}), 400
    with db() as c:
        cur = c.execute(
            "INSERT INTO orders (customer_name,phone,address,items_json,total) VALUES (?,?,?,?,?)",
            (name, phone, address, json.dumps(items), int(d.get("total", 0)))
        )
        return jsonify({"order_id": cur.lastrowid, "status": "created"}), 201

init_db()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
@app.get("/api/orders")
def list_orders():
    conn = get_db()
    rows = conn.execute(
        "SELECT id, customer_name, phone, address, total, created_at FROM orders ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])
    
