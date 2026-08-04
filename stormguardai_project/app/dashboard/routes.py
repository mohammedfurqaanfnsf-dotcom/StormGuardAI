from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models import WeatherData, Prediction, Alert, Shelter, EmergencyContact, UserReport
from app.services.weather_service import fetch_current_weather
from app.ml.model import FloodRiskModel
from app.services.prediction_service import save_prediction, generate_alert_if_needed
from app.services.location_service import get_browser_location_placeholder, get_nearby_shelters_placeholder
from app.utils.helpers import risk_to_badge
from datetime import datetime

dashboard_bp = Blueprint("dashboard", __name__)

ml_model = FloodRiskModel().load()

@dashboard_bp.route("/user")
@login_required
def user_dashboard():
    weather = WeatherData.query.filter_by(user_id=current_user.id).order_by(WeatherData.fetched_at.desc()).first()
    prediction = Prediction.query.filter_by(user_id=current_user.id).order_by(Prediction.created_at.desc()).first()
    alerts = Alert.query.filter_by(user_id=current_user.id).order_by(Alert.created_at.desc()).limit(5).all()
    shelters = Shelter.query.filter_by(is_active=True).all()
    emergency_contacts = EmergencyContact.query.filter_by(is_active=True).all()
    reports = UserReport.query.filter_by(user_id=current_user.id).order_by(UserReport.report_date.desc()).limit(5).all()
    return render_template(
        "user_dashboard.html",
        weather=weather,
        prediction=prediction,
        alerts=alerts,
        shelters=shelters,
        emergency_contacts=emergency_contacts,
        reports=reports,
        risk_to_badge=risk_to_badge,
    )

@dashboard_bp.route("/admin")
@login_required
def admin_dashboard():
    if current_user.role != "admin":
        flash("Admin access required.", "danger")
        return redirect(url_for("dashboard.user_dashboard"))
    total_users = current_user.__class__.query.count()
    total_predictions = Prediction.query.count()
    total_alerts = Alert.query.count()
    recent_reports = UserReport.query.order_by(UserReport.report_date.desc()).limit(10).all()
    latest_weather = WeatherData.query.order_by(WeatherData.fetched_at.desc()).limit(5).all()
    history = Prediction.query.order_by(Prediction.created_at.desc()).limit(20).all()
    return render_template(
        "admin_dashboard.html",
        total_users=total_users,
        total_predictions=total_predictions,
        total_alerts=total_alerts,
        recent_reports=recent_reports,
        latest_weather=latest_weather,
        history=history,
    )

@dashboard_bp.route("/refresh")
@login_required
def refresh_weather_and_predict():
    loc = get_browser_location_placeholder()
    weather = fetch_current_weather(loc["lat"], loc["lon"])

    weather_row = WeatherData(
        user_id=current_user.id,
        location_name="Current Location",
        latitude=loc["lat"],
        longitude=loc["lon"],
        temperature=weather["temperature"],
        humidity=weather["humidity"],
        rainfall=weather["rainfall"],
        wind_speed=weather["wind_speed"],
        pressure=weather["pressure"],
        condition=weather["condition"],
        fetched_at=datetime.utcnow(),
    )
    db.session.add(weather_row)
    db.session.commit()

    result = ml_model.predict(
        weather["temperature"],
        weather["humidity"],
        weather["rainfall"],
        weather["wind_speed"],
        weather["pressure"],
    )
    prediction = save_prediction(current_user.id, weather_row.id, "Current Location", result)
    alert = generate_alert_if_needed(current_user.id, prediction)

    flash(f"Prediction updated: {prediction.risk_level} ({prediction.risk_percentage}%).", "success")
    return redirect(url_for("dashboard.user_dashboard"))
