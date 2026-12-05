from datetime import datetime

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
)

from flask_login import login_required, current_user

from app import db

from app.models import (
    User,
    WeatherData,
    Prediction,
    Alert,
    Shelter,
    EmergencyContact,
    UserReport,
    SensorReading,
    SOSRequest,
)

from app.services.weather_service import fetch_current_weather

from app.ml.model import FloodRiskModel

from app.services.prediction_service import (
    save_prediction,
    generate_alert_if_needed,
)

from app.utils.helpers import risk_to_badge


# ============================================================
# DASHBOARD BLUEPRINT
# ============================================================

dashboard_bp = Blueprint(
    "dashboard",
    __name__
)


# ============================================================
# AI MODEL
# ============================================================

# Delay model loading until a prediction is requested so model-file issues do
# not prevent the web application from starting.
ml_model = FloodRiskModel()


# ============================================================
# ROLE HELPERS
# ============================================================

def is_disaster_team():
    """
    Check whether the currently logged-in user
    belongs to the Disaster Team.
    """

    return current_user.role in [
        "admin",
        "disaster_team",
    ]


def command_center_access_required():
    """
    Protect the Disaster Command Center.
    """

    if not is_disaster_team():

        flash(
            "🚫 Disaster Command Center access is restricted "
            "to authorized personnel.",
            "danger",
        )

        return False

    return True


# ============================================================
# CITIZEN DASHBOARD
# ============================================================

@dashboard_bp.route("/user")
@login_required
def user_dashboard():

    # --------------------------------------------------------
    # Latest weather
    # --------------------------------------------------------

    weather = (
        WeatherData.query
        .filter_by(
            user_id=current_user.id
        )
        .order_by(
            WeatherData.fetched_at.desc()
        )
        .first()
    )


    # --------------------------------------------------------
    # Latest AI prediction
    # --------------------------------------------------------

    prediction = (
        Prediction.query
        .filter_by(
            user_id=current_user.id
        )
        .order_by(
            Prediction.created_at.desc()
        )
        .first()
    )


    # --------------------------------------------------------
    # Recent alerts
    # --------------------------------------------------------

    alerts = (
        Alert.query
        .filter_by(
            user_id=current_user.id
        )
        .order_by(
            Alert.created_at.desc()
        )
        .limit(5)
        .all()
    )


    # --------------------------------------------------------
    # Active shelters
    # --------------------------------------------------------

    shelters = (
        Shelter.query
        .filter_by(
            is_active=True
        )
        .all()
    )


    # --------------------------------------------------------
    # Emergency contacts
    # --------------------------------------------------------

    emergency_contacts = (
        EmergencyContact.query
        .filter_by(
            is_active=True
        )
        .all()
    )


    # --------------------------------------------------------
    # Citizen reports
    # --------------------------------------------------------

    reports = (
        UserReport.query
        .filter_by(
            user_id=current_user.id
        )
        .order_by(
            UserReport.report_date.desc()
        )
        .limit(5)
        .all()
    )


    # --------------------------------------------------------
    # Latest IoT sensor reading
    #
    # Currently this will be empty until Arduino/IoT
    # sensors are connected.
    # --------------------------------------------------------

    latest_sensor = (
        SensorReading.query
        .order_by(
            SensorReading.recorded_at.desc()
        )
        .first()
    )


    # --------------------------------------------------------
    # Latest SOS request
    # --------------------------------------------------------

    latest_sos = (
        SOSRequest.query
        .filter_by(
            user_id=current_user.id
        )
        .order_by(
            SOSRequest.created_at.desc()
        )
        .first()
    )


    # --------------------------------------------------------
    # Render dashboard
    # --------------------------------------------------------

    return render_template(
        "user_dashboard.html",

        weather=weather,

        prediction=prediction,

        alerts=alerts,

        shelters=shelters,

        emergency_contacts=emergency_contacts,

        reports=reports,

        latest_sensor=latest_sensor,

        latest_sos=latest_sos,

        risk_to_badge=risk_to_badge,
    )


# ============================================================
# DISASTER COMMAND CENTER
# ============================================================

@dashboard_bp.route("/command-center")
@login_required
def command_center():

    # =========================================================
    # SECURITY
    # =========================================================

    if not command_center_access_required():
        return redirect(
            url_for("dashboard.user_dashboard")
        )

    # =========================================================
    # PLATFORM STATISTICS
    # =========================================================

    total_users = User.query.count()

    total_predictions = Prediction.query.count()

    total_alerts = Alert.query.count()

    total_sensors = SensorReading.query.count()

    total_sos = SOSRequest.query.count()

    # =========================================================
    # SENSOR STATUS
    # =========================================================

    online_sensors = (
        SensorReading.query
        .filter_by(status="Online")
        .count()
    )

    offline_sensors = max(
        total_sensors - online_sensors,
        0
    )

    # =========================================================
    # RECENT SOS
    # =========================================================

    recent_sos = (
        SOSRequest.query
        .order_by(
            SOSRequest.created_at.desc()
        )
        .limit(10)
        .all()
    )

    # =========================================================
    # SOS DETAILS
    #
    # IMPORTANT:
    # Keep this inside command_center().
    # Do NOT put it at the left margin.
    # =========================================================

    sos_details = []

    for sos in recent_sos:

        user = None

        # Try to obtain the citizen connected to the SOS
        if hasattr(sos, "user_id") and sos.user_id:

            try:
                user = User.query.get(sos.user_id)
            except Exception:
                user = None

        # -----------------------------------------------------
        # Citizen information
        # -----------------------------------------------------

        citizen_name = "Unknown Citizen"

        citizen_email = "Not available"

        citizen_user_id = (
            getattr(sos, "user_id", None)
            or "N/A"
        )

        if user:

            citizen_name = (
                getattr(user, "name", None)
                or getattr(user, "full_name", None)
                or getattr(user, "username", None)
                or "Registered Citizen"
            )

            citizen_email = (
                getattr(user, "email", None)
                or "Not available"
            )

        # -----------------------------------------------------
        # SOS location
        # -----------------------------------------------------

        latitude = getattr(
            sos,
            "latitude",
            None
        )

        longitude = getattr(
            sos,
            "longitude",
            None
        )

        # -----------------------------------------------------
        # SOS message
        # -----------------------------------------------------

        message = (
            getattr(sos, "message", None)
            or getattr(sos, "description", None)
            or "Emergency SOS request received."
        )

        # -----------------------------------------------------
        # SOS status
        # -----------------------------------------------------

        status = (
            getattr(sos, "status", None)
            or "Pending"
        )

        # -----------------------------------------------------
        # Create dashboard object
        # -----------------------------------------------------

        sos_details.append({
            "id": sos.id,

            "created_at": sos.created_at,

            "status": status,

            "name": citizen_name,

            "email": citizen_email,

            "user_id": citizen_user_id,

            "latitude": latitude,

            "longitude": longitude,

            "message": message,
        })

    # =========================================================
    # RECENT SENSOR READINGS
    # =========================================================

    recent_sensors = (
        SensorReading.query
        .order_by(
            SensorReading.recorded_at.desc()
        )
        .limit(10)
        .all()
    )

    # =========================================================
    # RECENT CITIZEN REPORTS
    # =========================================================

    recent_reports = (
        UserReport.query
        .order_by(
            UserReport.report_date.desc()
        )
        .limit(10)
        .all()
    )

    # =========================================================
    # LATEST WEATHER
    # =========================================================

    latest_weather = (
        WeatherData.query
        .order_by(
            WeatherData.fetched_at.desc()
        )
        .limit(5)
        .all()
    )

    # =========================================================
    # PREDICTION HISTORY
    # =========================================================

    history = (
        Prediction.query
        .order_by(
            Prediction.created_at.desc()
        )
        .limit(20)
        .all()
    )

    # =========================================================
    # ACTIVE SHELTERS
    # =========================================================

    active_shelters = (
        Shelter.query
        .filter_by(
            is_active=True
        )
        .all()
    )

    # =========================================================
    # EMERGENCY CONTACTS
    # =========================================================

    emergency_contacts = (
        EmergencyContact.query
        .filter_by(
            is_active=True
        )
        .all()
    )

    # =========================================================
    # COMMAND CENTER
    # =========================================================

    return render_template(
        "admin_dashboard.html",

        total_users=total_users,

        total_predictions=total_predictions,

        total_alerts=total_alerts,

        total_sensors=total_sensors,

        total_sos=total_sos,

        online_sensors=online_sensors,

        offline_sensors=offline_sensors,

        recent_sos=recent_sos,

        sos_details=sos_details,

        recent_sensors=recent_sensors,

        recent_reports=recent_reports,

        latest_weather=latest_weather,

        history=history,

        active_shelters=active_shelters,

        emergency_contacts=emergency_contacts,
    )

# ============================================================
# OLD ADMIN ROUTE
# ============================================================

@dashboard_bp.route("/admin")
@login_required
def admin_dashboard():

    """
    Compatibility route.

    Existing links using /dashboard/admin
    are redirected to the new Command Center.
    """

    return redirect(
        url_for(
            "dashboard.command_center"
        )
    )


# ============================================================
# REFRESH WEATHER + AI PREDICTION
# ============================================================

@dashboard_bp.route("/refresh")
@login_required
def refresh_weather_and_predict():

    # --------------------------------------------------------
    # Get REAL browser coordinates
    #
    # JavaScript must call:
    #
    # /dashboard/refresh?lat=...&lon=...
    # --------------------------------------------------------

    latitude = request.args.get(
        "lat",
        type=float
    )

    longitude = request.args.get(
        "lon",
        type=float
    )


    # --------------------------------------------------------
    # Make sure location exists
    # --------------------------------------------------------

    if latitude is None or longitude is None:

        flash(
            "📍 Please detect your current location first.",
            "warning"
        )

        return redirect(
            url_for(
                "dashboard.user_dashboard"
            )
        )


    # --------------------------------------------------------
    # Validate latitude
    # --------------------------------------------------------

    if not (-90 <= latitude <= 90):

        flash(
            "⚠️ Invalid latitude received.",
            "danger"
        )

        return redirect(
            url_for(
                "dashboard.user_dashboard"
            )
        )


    # --------------------------------------------------------
    # Validate longitude
    # --------------------------------------------------------

    if not (-180 <= longitude <= 180):

        flash(
            "⚠️ Invalid longitude received.",
            "danger"
        )

        return redirect(
            url_for(
                "dashboard.user_dashboard"
            )
        )


    # --------------------------------------------------------
    # Fetch LIVE weather
    # --------------------------------------------------------

    try:

        weather = fetch_current_weather(
            latitude,
            longitude
        )

    except Exception as error:

        flash(
            f"🌦️ Unable to fetch live weather data: {error}",
            "danger"
        )

        return redirect(
            url_for(
                "dashboard.user_dashboard"
            )
        )


    # --------------------------------------------------------
    # Save live weather
    # --------------------------------------------------------

    weather_row = WeatherData(

        user_id=current_user.id,

        location_name="Current Location",

        latitude=latitude,

        longitude=longitude,

        temperature=weather["temperature"],

        humidity=weather["humidity"],

        rainfall=weather["rainfall"],

        wind_speed=weather["wind_speed"],

        pressure=weather["pressure"],

        condition=weather["condition"],

        fetched_at=datetime.utcnow(),
    )


    db.session.add(
        weather_row
    )

    db.session.commit()


    # --------------------------------------------------------
    # AI FLOOD RISK PREDICTION
    # --------------------------------------------------------

    try:

        result = ml_model.predict(

            weather["temperature"],

            weather["humidity"],

            weather["rainfall"],

            weather["wind_speed"],

            weather["pressure"],
        )

    except Exception as error:

        flash(
            f"🤖 AI prediction failed: {error}",
            "danger"
        )

        return redirect(
            url_for(
                "dashboard.user_dashboard"
            )
        )


    # --------------------------------------------------------
    # Save prediction
    # --------------------------------------------------------

    prediction = save_prediction(
        current_user.id,
        "Current Location",
        weather_row.id,
        result,
    )


    # --------------------------------------------------------
    # Generate alert if required
    # --------------------------------------------------------

    generate_alert_if_needed(

        current_user.id,

        prediction,
    )


    # --------------------------------------------------------
    # Success
    # --------------------------------------------------------

    flash(

        f"📍 Live weather updated successfully. "
        f"🤖 Flood risk: "
        f"{prediction.risk_level} "
        f"({prediction.risk_percentage}%).",

        "success",
    )


    return redirect(
        url_for(
            "dashboard.user_dashboard"
        )
    )


# ============================================================
# EMERGENCY SOS PAGE
# ============================================================

@dashboard_bp.route(
    "/sos",
    methods=["GET", "POST"]
)
@login_required
def emergency_sos():

    # --------------------------------------------------------
    # OPEN SOS PAGE
    # --------------------------------------------------------

    if request.method == "GET":

        return render_template(
            "sos.html"
        )


    # --------------------------------------------------------
    # RECEIVE REAL GPS
    # --------------------------------------------------------

    latitude = request.form.get(
        "latitude",
        type=float
    )

    longitude = request.form.get(
        "longitude",
        type=float
    )


    # --------------------------------------------------------
    # RECEIVE MESSAGE
    # --------------------------------------------------------

    message = request.form.get(
        "message",
        "Emergency SOS"
    ).strip()


    # --------------------------------------------------------
    # LOCATION REQUIRED
    # --------------------------------------------------------

    if latitude is None or longitude is None:

        flash(
            "📍 Your real location could not be detected. "
            "Please allow location permission and try again.",
            "danger"
        )

        return redirect(
            url_for(
                "dashboard.emergency_sos"
            )
        )


    # --------------------------------------------------------
    # VALIDATE LATITUDE
    # --------------------------------------------------------

    if not (-90 <= latitude <= 90):

        flash(
            "⚠️ Invalid latitude.",
            "danger"
        )

        return redirect(
            url_for(
                "dashboard.emergency_sos"
            )
        )


    # --------------------------------------------------------
    # VALIDATE LONGITUDE
    # --------------------------------------------------------

    if not (-180 <= longitude <= 180):

        flash(
            "⚠️ Invalid longitude.",
            "danger"
        )

        return redirect(
            url_for(
                "dashboard.emergency_sos"
            )
        )


    # --------------------------------------------------------
    # CREATE REAL SOS REQUEST
    # --------------------------------------------------------

    sos = SOSRequest(

        user_id=current_user.id,

        latitude=latitude,

        longitude=longitude,

        message=message or "Emergency SOS",

        status="Pending",

        created_at=datetime.utcnow(),
    )


    db.session.add(
        sos
    )

    db.session.commit()


    # --------------------------------------------------------
    # SUCCESS MESSAGE
    # --------------------------------------------------------

    flash(

        "🚨 Emergency SOS sent successfully. "
        "Your real location has been shared "
        "with the Disaster Team.",

        "danger"
    )


    return redirect(
        url_for(
            "dashboard.user_dashboard"
        )
    )


# ============================================================
# SOS STATUS UPDATE
# ============================================================

@dashboard_bp.route(
    "/sos/<int:sos_id>/status",
    methods=["POST"]
)
@login_required
def update_sos_status(sos_id):

    # --------------------------------------------------------
    # Disaster Team only
    # --------------------------------------------------------

    if not command_center_access_required():

        return redirect(
            url_for(
                "dashboard.user_dashboard"
            )
        )


    # --------------------------------------------------------
    # Find SOS
    # --------------------------------------------------------

    sos = SOSRequest.query.get_or_404(
        sos_id
    )


    # --------------------------------------------------------
    # Requested status
    # --------------------------------------------------------

    new_status = request.form.get(
        "status",
        ""
    ).strip()


    allowed_statuses = [
        "Pending",
        "Responding",
        "Resolved",
        "Cancelled",
    ]


    # --------------------------------------------------------
    # Validate status
    # --------------------------------------------------------

    if new_status not in allowed_statuses:

        flash(
            "⚠️ Invalid SOS status.",
            "danger"
        )

        return redirect(
            url_for(
                "dashboard.command_center"
            )
        )


    # --------------------------------------------------------
    # Update
    # --------------------------------------------------------

    sos.status = new_status

    db.session.commit()


    flash(

        f"🚨 SOS #{sos.id} status updated to "
        f"{new_status}.",

        "success"
    )


    return redirect(
        url_for(
            "dashboard.command_center"
        )
    )


# ============================================================
# SOS DETAILS
# ============================================================

@dashboard_bp.route(
    "/sos/<int:sos_id>"
)
@login_required
def sos_details(sos_id):

    sos = SOSRequest.query.get_or_404(
        sos_id
    )


    # --------------------------------------------------------
    # Citizen can only view own SOS
    # Disaster Team can view all
    # --------------------------------------------------------

    if (

        not is_disaster_team()

        and sos.user_id != current_user.id

    ):

        flash(
            "🚫 You are not authorized to view this SOS.",
            "danger"
        )

        return redirect(
            url_for(
                "dashboard.user_dashboard"
            )
        )


    return render_template(
        "sos_details.html",
        sos=sos
    )


# ============================================================
# QUICK SOS API / JSON ENDPOINT
# ============================================================

@dashboard_bp.route(
    "/api/sos",
    methods=["POST"]
)
@login_required
def create_sos_api():

    # --------------------------------------------------------
    # Accept JSON
    # --------------------------------------------------------

    data = request.get_json(
        silent=True
    ) or {}


    latitude = data.get(
        "latitude"
    )

    longitude = data.get(
        "longitude"
    )

    message = data.get(
        "message",
        "Emergency SOS"
    )


    # --------------------------------------------------------
    # Convert coordinates
    # --------------------------------------------------------

    try:

        latitude = float(
            latitude
        )

        longitude = float(
            longitude
        )

    except (
        TypeError,
        ValueError
    ):

        return {
            "success": False,
            "message": "Valid latitude and longitude are required."
        }, 400


    # --------------------------------------------------------
    # Validate
    # --------------------------------------------------------

    if not (-90 <= latitude <= 90):

        return {
            "success": False,
            "message": "Invalid latitude."
        }, 400


    if not (-180 <= longitude <= 180):

        return {
            "success": False,
            "message": "Invalid longitude."
        }, 400


    # --------------------------------------------------------
    # Save SOS
    # --------------------------------------------------------

    sos = SOSRequest(

        user_id=current_user.id,

        latitude=latitude,

        longitude=longitude,

        message=str(
            message
        ).strip() or "Emergency SOS",

        status="Pending",

        created_at=datetime.utcnow(),
    )


    db.session.add(
        sos
    )

    db.session.commit()


    # --------------------------------------------------------
    # JSON RESPONSE
    # --------------------------------------------------------

    return {

        "success": True,

        "message": "Emergency SOS created successfully.",

        "sos": {

            "id": sos.id,

            "latitude": sos.latitude,

            "longitude": sos.longitude,

            "message": sos.message,

            "status": sos.status,

            "created_at": sos.created_at.isoformat(),
        }

    }, 201

@dashboard_bp.route(
    "/command-center/sos/<int:sos_id>/respond",
    methods=["POST"]
)
@login_required
def respond_to_sos(sos_id):

    # =========================================================
    # SECURITY
    # =========================================================

    if not command_center_access_required():
        return redirect(
            url_for("dashboard.user_dashboard")
        )

    # =========================================================
    # FIND SOS
    # =========================================================

    sos = SOSRequest.query.get_or_404(sos_id)

    # =========================================================
    # PREVENT DUPLICATE RESPONSE
    # =========================================================

    if sos.status in ["Responding", "Resolved", "Cancelled"]:

        flash(
            f"SOS #{sos.id} has already been processed.",
            "warning"
        )

        return redirect(
            url_for("dashboard.command_center")
        )

    # =========================================================
    # UPDATE SOS STATUS
    # =========================================================

    sos.status = "Responding"

    # =========================================================
    # CREATE CITIZEN ALERT
    # =========================================================

    response_alert = Alert(
        user_id=sos.user_id,

        title="🚨 Disaster Team Responding",

        message=(
            f"Your SOS request #{sos.id} has been received "
            "and is currently being handled by the "
            "StormGuardAI Disaster Response Team. "
            "Please stay in a safe location. "
            "Your shared GPS location is available to responders."
        ),

        created_at=datetime.utcnow()
    )

    db.session.add(response_alert)

    # =========================================================
    # SAVE EVERYTHING
    # =========================================================

    db.session.commit()

    # =========================================================
    # CONFIRM TO DISASTER TEAM
    # =========================================================

    flash(
        f"🚨 SOS #{sos.id} is now being handled by "
        "the Disaster Response Team.",
        "success"
    )

    # =========================================================
    # RETURN TO COMMAND CENTER
    # =========================================================

    return redirect(
        url_for("dashboard.command_center")
    )
