from flask import Flask, render_template, request, redirect, session, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
import os
app = Flask(__name__)
app.secret_key = "supersecret"

# ---------- DB ----------
def get_db():
    return sqlite3.connect("database.db")

def init_db():
    conn = get_db()
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        email TEXT UNIQUE,
        password TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS faculty (
        id INTEGER PRIMARY KEY,
        name TEXT,
        department TEXT,
        lat REAL,
        lng REAL
    )
    """)

    conn.commit()
    conn.close()

init_db()

# ---------- LOGIN ----------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db()
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE email=?", (email,))
        user = c.fetchone()
        conn.close()

        if user and check_password_hash(user[2], password):
            session["user"] = email
            return redirect("/dashboard")

        flash("Invalid login ❌")

    return render_template("login.html")

# ---------- REGISTER ----------
@app.route("/register", methods=["POST"])
def register():
    email = request.form["email"]
    password = generate_password_hash(request.form["password"])

    conn = get_db()
    c = conn.cursor()

    try:
        c.execute("INSERT INTO users (email, password) VALUES (?, ?)", (email, password))
        conn.commit()
        flash("Registered successfully ✅")
    except:
        flash("User already exists ❌")

    conn.close()
    return redirect("/")

# ---------- DASHBOARD ----------
@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "user" not in session:
        return redirect("/")

    conn = get_db()
    c = conn.cursor()

    # ADD FACULTY
    if request.method == "POST":
        c.execute("INSERT INTO faculty (name, department, lat, lng) VALUES (?, ?, ?, ?)",
                  (request.form["name"],
                   request.form["department"],
                   request.form["lat"],
                   request.form["lng"]))
        conn.commit()
        flash("Faculty added ✅")

    c.execute("SELECT * FROM faculty")
    data = c.fetchall()
    conn.close()

    return render_template("dashboard.html", data=data, user=session["user"])

# ---------- DELETE ----------
@app.route("/delete/<int:id>")
def delete(id):
    conn = get_db()
    c = conn.cursor()
    c.execute("DELETE FROM faculty WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/dashboard")

# ---------- LOGOUT ----------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# ---------- RUN ----------
if __name__ == "__main__":
    app.run(debug=True)



if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))