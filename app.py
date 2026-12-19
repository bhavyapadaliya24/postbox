import os
from flask import Flask, flash, redirect, render_template, request, session, url_for
from sqlalchemy import or_
from models import User, db

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "postbox-dev-secret-key")
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///postbox.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)
with app.app_context():
    db.create_all()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        identifier = (
            request.form.get("identifier")
            or request.form.get("email")
            or request.form.get("username")
            or ""
        ).strip()
        password = request.form.get("password", "")
        remember = bool(request.form.get("remember"))

        if not identifier or not password:
            flash("Username or email and password are required!", "error")
            return render_template("login.html")

        user = User.query.filter(
            or_(User.email == identifier, User.name == identifier)
        ).first()

        if not user or not user.check_password(password):
            flash("Invalid username, email, or password!", "error")
            return render_template("login.html")

        session["user_id"] = user.id
        session["username"] = user.name
        session.permanent = remember

        flash("Login successful!", "success")
        return redirect(url_for("dashboard"))
    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not username or not email or not password:
            flash("All fields are required!", "error")
            return render_template("register.html")

        if password != confirm_password:
            flash("Passwords do not match!", "error")
            return render_template("register.html")

        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash("Email already registered!", "error")
            return render_template("register.html")

        existing_username = User.query.filter_by(name=username).first()
        if existing_username:
            flash("Username already taken!", "error")
            return render_template("register.html")

        new_user = User(name=username, email=email)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()

        flash("Registration successful! Please login.", "success")
        return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    user_id = session.get("user_id")
    if not user_id:
        flash("Please login to view your dashboard.", "error")
        return redirect(url_for("login"))

    user = db.session.get(User, user_id)
    if not user:
        session.clear()
        flash("Session expired. Please login again.", "error")
        return redirect(url_for("login"))

    if request.method == "POST":
        recipient = request.form.get("recipient", "").strip()
        subject = request.form.get("subject", "").strip()
        body = request.form.get("body", "").strip()

        if not recipient or not subject or not body:
            flash("Recipient, subject, and body are required.", "error")
        else:
            flash(f"Message to {recipient} is ready to send once email sending is connected.", "success")
        return redirect(url_for("dashboard"))

    # Sample dashboard data until email sending and history models are connected
    stats = {
        "sent_today": "12 / 500",
        "delivery_rate": "98%",
    }
    connection = {
        "connected": True,
        "label": "Gmail connected",
    }
    emails = [
        {
            "recipient": "alex@northstar.io",
            "subject": "Weekly project update",
            "status": "Sent",
            "error": "",
            "time": "10:24 AM",
        },
        {
            "recipient": "billing@acme.com",
            "subject": "Invoice #2048 attached",
            "status": "Sent",
            "error": "",
            "time": "09:42 AM",
        },
        {
            "recipient": "sara.patel@designlab.co",
            "subject": "Meeting follow-up notes",
            "status": "Failed",
            "error": "Wrong app password",
            "time": "Yesterday",
        },
        {
            "recipient": "team@postbox.app",
            "subject": "Welcome to Post Box",
            "status": "Sent",
            "error": "",
            "time": "Dec 17",
        },
    ]

    return render_template(
        "dashboard.html",
        user=user,
        stats=stats,
        connection=connection,
        emails=emails,
    )


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)
