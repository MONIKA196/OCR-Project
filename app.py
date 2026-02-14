from flask import Flask, flash, render_template, request, redirect, session
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
import os

app = Flask(__name__)
app.secret_key = "secret123"

# ---------------- FILE UPLOAD CONFIG ----------------
UPLOAD_FOLDER = "static/uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# ---------------- DATABASE CONNECTION ----------------
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="moni@@naga17N5",
    database="ocr_project"
)

# Use dictionary cursor everywhere
cursor = db.cursor(dictionary=True)

# ---------------- REGISTER ----------------
@app.route("/", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = generate_password_hash(request.form["password"])
        phone = request.form.get("phone", "")

        cursor.execute(
            "INSERT INTO users (name, email, password, phone) VALUES (%s, %s, %s, %s)",
            (name, email, password, phone)
        )
        db.commit()

        flash("Registration successful! Please login.", "success")
        return redirect("/login")

    return render_template("register.html")

# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
        user = cursor.fetchone()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["name"] = user["name"]
            session["email"] = user["email"]
            session["phone"] = user.get("phone")

            return redirect("/home")

        flash("Invalid email or password", "error")

    return render_template("login.html")

# ---------------- HOME ----------------
@app.route("/home")
def home():
    if "user_id" not in session:
        return redirect("/login")

    return render_template("home.html", name=session["name"])

# ---------------- OCR ----------------
@app.route("/ocr")
def ocr():
    if "user_id" not in session:
        return redirect("/login")

    return render_template("ocr.html")

# ---------------- PROFILE ----------------
@app.route("/profile")
def profile():
    if "user_id" not in session:
        return redirect("/login")

    user = {
        "name": session.get("name"),
        "email": session.get("email"),
        "phone": session.get("phone")
    }

    return render_template("profile.html", user=user)

# ---------------- UPDATE PROFILE ----------------
@app.route("/update-profile", methods=["POST"])
def update_profile():
    if "user_id" not in session:
        return redirect("/login")

    name = request.form["name"]
    phone = request.form["phone"]
    user_id = session["user_id"]

    cursor.execute(
        "UPDATE users SET name=%s, phone=%s WHERE id=%s",
        (name, phone, user_id)
    )
    db.commit()

    # Update session so changes show immediately
    session["name"] = name
    session["phone"] = phone

    flash("Profile updated successfully!", "success")
    return redirect("/profile")

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

# ---------------- RUN APP ----------------
if __name__ == "__main__":
    app.run(debug=True)
