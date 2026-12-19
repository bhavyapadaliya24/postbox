import os
from flask import Flask, flash, redirect, render_template, request, session, url_for
from sqlalchemy import func, or_
from sqlalchemy.exc import IntegrityError
from models import User, db

app = Flask(__name__)
os.makedirs(app.instance_path, exist_ok=True)
default_db_path = os.path.join(app.instance_path, "postbox.db")

app.secret_key = os.environ.get("SECRET_KEY", "postbox-dev-secret-key")
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", f"sqlite:///{default_db_path}")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)
with app.app_context():
    db.create_all()


def _current_user():
    """Return the signed-in User from session, clearing stale sessions."""
    user_id = session.get("user_id")
    if not user_id:
        return None
    user = db.session.get(User, user_id)
    if not user:
        session.clear()
        return None
    return user


@app.route("/")
def home():
    if _current_user():
        return redirect(url_for("dashboard"))
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if _current_user():
        return redirect(url_for("dashboard"))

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
        if not user:
            lower_id = identifier.lower()
            user = User.query.filter(
                or_(
                    func.lower(User.email) == lower_id,
                    func.lower(User.name) == lower_id,
                )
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
    if _current_user():
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not username or not email or not password:
            flash("All fields are required!", "error")
            return render_template("register.html")

        if len(password) < 8:
            flash("Password must be at least 8 characters.", "error")
            return render_template("register.html")

        if password != confirm_password:
            flash("Passwords do not match!", "error")
            return render_template("register.html")

        existing_user = User.query.filter(func.lower(User.email) == email).first()
        if existing_user:
            flash("Email already registered!", "error")
            return render_template("register.html")

        existing_username = User.query.filter(func.lower(User.name) == username.lower()).first()
        if existing_username:
            flash("Username already taken!", "error")
            return render_template("register.html")

        new_user = User(name=username, email=email)
        new_user.set_password(password)
        try:
            db.session.add(new_user)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash("That username or email is already registered.", "error")
            return render_template("register.html")

        flash("Registration successful! Please login.", "success")
        return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    user = _current_user()
    if not user:
        flash("Please login to view your dashboard.", "error")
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


@app.route("/settings", methods=["GET", "POST"])
def settings():
    user = _current_user()
    if not user:
        flash("Please login to view your settings.", "error")
        return redirect(url_for("login"))

    if request.method == "POST":
        action = request.form.get("action", "save")
        if action == "test":
            flash("Connection test will be connected in the backend step.", "info")
        else:
            flash("Settings saving will be connected in the backend step.", "info")
        return render_template("settings.html", user=user)

    return render_template("settings.html", user=user)


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)
