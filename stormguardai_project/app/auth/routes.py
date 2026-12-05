from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user

from app import db
from app.models import User


auth_bp = Blueprint("auth", __name__)


# ============================================================
# REGISTER
# ============================================================

@auth_bp.route("/register", methods=["GET", "POST"])
def register():

    # If already logged in, don't show registration page
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.user_dashboard"))

    if request.method == "POST":

        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        # -----------------------------
        # Validation
        # -----------------------------

        if not full_name or not email or not password:
            flash(
                "Please complete all required fields.",
                "danger"
            )
            return redirect(url_for("auth.register"))

        if len(password) < 6:
            flash(
                "Password must contain at least 6 characters.",
                "danger"
            )
            return redirect(url_for("auth.register"))

        if password != confirm_password:
            flash(
                "Passwords do not match.",
                "danger"
            )
            return redirect(url_for("auth.register"))

        # -----------------------------
        # Check existing user
        # -----------------------------

        existing_user = User.query.filter_by(
            email=email
        ).first()

        if existing_user:
            flash(
                "An account with this email already exists.",
                "warning"
            )
            return redirect(url_for("auth.register"))

        # -----------------------------
        # Create Citizen Account
        # -----------------------------

        user = User(
            full_name=full_name,
            email=email,
            role="user"
        )

        user.set_password(password)

        db.session.add(user)
        db.session.commit()

        flash(
            "🎉 Account created successfully! Please login.",
            "success"
        )

        return redirect(url_for("auth.login"))

    return render_template("register.html")


# ============================================================
# LOGIN
# ============================================================

@auth_bp.route("/login", methods=["GET", "POST"])
def login():

    if current_user.is_authenticated:

        if current_user.role in ["admin", "disaster_team"]:
            return redirect(
                url_for("dashboard.admin_dashboard")
            )

        return redirect(
            url_for("dashboard.user_dashboard")
        )

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        # -----------------------------
        # Basic validation
        # -----------------------------

        if not email or not password:

            flash(
                "Please enter your email and password.",
                "danger"
            )

            return redirect(url_for("auth.login"))

        # -----------------------------
        # Find user
        # -----------------------------

        user = User.query.filter_by(
            email=email
        ).first()

        # -----------------------------
        # Check credentials
        # -----------------------------

        if user and user.check_password(password):

            login_user(user)

            flash(
                f"Welcome back, {user.full_name}! 👋",
                "success"
            )

            # -----------------------------
            # ROLE BASED REDIRECTION
            # -----------------------------

            if user.role in ["admin", "disaster_team"]:

                return redirect(
                    url_for("dashboard.admin_dashboard")
                )

            return redirect(
                url_for("dashboard.user_dashboard")
            )

        # -----------------------------
        # Invalid login
        # -----------------------------

        flash(
            "❌ Invalid email or password.",
            "danger"
        )

    return render_template("login.html")


# ============================================================
# DISASTER TEAM LOGIN
# ============================================================

@auth_bp.route("/team-login", methods=["GET", "POST"])
def team_login():

    if current_user.is_authenticated:

        if current_user.role in ["admin", "disaster_team"]:
            return redirect(
                url_for("dashboard.admin_dashboard")
            )

        return redirect(
            url_for("dashboard.user_dashboard")
        )

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(
            email=email
        ).first()

        if not user:

            flash(
                "❌ Disaster Team account not found.",
                "danger"
            )

            return redirect(url_for("auth.team_login"))

        if user.role not in ["admin", "disaster_team"]:

            flash(
                "⚠️ This account is not authorized for Disaster Team access.",
                "danger"
            )

            return redirect(url_for("auth.team_login"))

        if not user.check_password(password):

            flash(
                "❌ Invalid Disaster Team credentials.",
                "danger"
            )

            return redirect(url_for("auth.team_login"))

        login_user(user)

        flash(
            f"🚨 Welcome to StormGuardAI Command Center, {user.full_name}!",
            "success"
        )

        return redirect(
            url_for("dashboard.admin_dashboard")
        )

    return render_template("team_login.html")


# ============================================================
# LOGOUT
# ============================================================

@auth_bp.route("/logout")
@login_required
def logout():

    logout_user()

    flash(
        "You have been safely logged out.",
        "success"
    )

    return redirect(
        url_for("main.index")
    )