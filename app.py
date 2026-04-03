from flask import Flask, render_template, request, redirect, session
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "secret_key"

# ---------------- DATABASE ---------------- #

def get_db():
    conn = sqlite3.connect("store.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()

    conn.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        price TEXT,
        category TEXT,
        size TEXT,
        image TEXT,
        description TEXT
    )
    """)

    conn.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT,
        password TEXT
    )
    """)

    conn.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_email TEXT,
        product_name TEXT,
        price TEXT,
        address TEXT,
        date TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

# ---------------- HOME ---------------- #

@app.route("/")
def index():
    conn = get_db()
    products = conn.execute("SELECT * FROM products").fetchall()
    conn.close()
    return render_template("index.html", products=products)

# ---------------- PRODUCT PAGE ---------------- #

@app.route("/product/<int:id>")
def product(id):
    conn = get_db()
    product = conn.execute(
        "SELECT * FROM products WHERE id=?",
        (id,)
    ).fetchone()
    conn.close()
    return render_template("product.html", product=product)

# ---------------- ADMIN ---------------- #

@app.route("/admin")
def admin():
    conn = get_db()
    products = conn.execute("SELECT * FROM products").fetchall()
    conn.close()
    return render_template("admin.html", products=products)

# ---------------- ADD PRODUCT ---------------- #

@app.route("/add", methods=["GET", "POST"])
def add_product():
    if request.method == "POST":
        conn = get_db()
        conn.execute("""
            INSERT INTO products (name, price, category, size, image, description)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            request.form["name"],
            request.form["price"],
            request.form["category"],
            request.form["size"],
            request.form["image"],
            request.form["description"]
        ))
        conn.commit()
        conn.close()
        return redirect("/admin")

    return render_template("add_product.html")

# ---------------- DELETE PRODUCT ---------------- #

@app.route("/delete/<int:id>")
def delete(id):
    conn = get_db()
    conn.execute("DELETE FROM products WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/admin")

# ---------------- SIGNUP ---------------- #

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        conn = get_db()
        conn.execute("""
            INSERT INTO users (name, email, password)
            VALUES (?, ?, ?)
        """, (
            request.form["name"],
            request.form["email"],
            request.form["password"]
        ))
        conn.commit()
        conn.close()
        return redirect("/login")

    return render_template("signup.html")

# ---------------- LOGIN ---------------- #

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        conn = get_db()
        user = conn.execute("""
            SELECT * FROM users
            WHERE email=? AND password=?
        """, (
            request.form["email"],
            request.form["password"]
        )).fetchone()
        conn.close()

        if user:
            session["user"] = user["email"]
            return redirect("/")
        else:
            return "Invalid Credentials"

    return render_template("login.html")

# ---------------- LOGOUT ---------------- #

@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/")

# ---------------- ORDER ---------------- #

@app.route("/order/<int:product_id>", methods=["POST"])
def order(product_id):
    if "user" not in session:
        return redirect("/login")

    conn = get_db()
    product = conn.execute(
        "SELECT * FROM products WHERE id=?",
        (product_id,)
    ).fetchone()

    conn.execute("""
        INSERT INTO orders (user_email, product_name, price, address, date)
        VALUES (?, ?, ?, ?, ?)
    """, (
        session["user"],
        product["name"],
        product["price"],
        request.form["address"],
        datetime.now()
    ))

    conn.commit()
    conn.close()

    return "Order Placed Successfully!"

# ---------------- RUN ---------------- #

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
