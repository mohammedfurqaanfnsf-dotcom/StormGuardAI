from datetime import datetime, timedelta
import math

from flask import (
    Blueprint,
    jsonify,
    request,
    current_app,
)
from flask_login import login_required, current_user
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired

from app import db
from app.models import (
    User,
    WeatherData,
    Prediction,
    Alert,
    Shelter,
    SensorReading,
    SOSRequest,
    DisasterIncident,
    DisasterAlertDelivery,
)


api_bp = Blueprint("api", __name__, url_prefix="/api")


# ============================================================
# API TOKEN HELPERS
# ============================================================

TOKEN_MAX_AGE = 60 * 60 * 24 * 30  # 30 days


def get_serializer():
    """
    Creates a secure token serializer using Flask's SECRET_KEY.
    """

    from flask import current_app

    return URLSafeTimedSerializer(
        current_app.config["SECRET_KEY"],
        salt="stormguardai-mobile-api"
    )


def create_api_token(user_id):
    """
    Generate a secure mobile API token.
    """

    serializer = get_serializer()

    return serializer.dumps({
        "user_id": int(user_id)
    })


def get_token_user():
    """
    Read and validate:

        Authorization: Bearer <token>

    Returns the authenticated User or None.
    """

    authorization = request.headers.get("Authorization", "")

    if not authorization.startswith("Bearer "):
        return None

    token = authorization[7:].strip()

    if not token:
        return None

    serializer = get_serializer()

    try:

        data = serializer.loads(
            token,
            max_age=TOKEN_MAX_AGE
        )

        user_id = data.get("user_id")

        if not user_id:
            return None

        return User.query.get(int(user_id))

    except (BadSignature, SignatureExpired, ValueError, TypeError):

        return None


def mobile_auth_required(function):
    """
    API authentication decorator.

    Supports:

        Authorization: Bearer TOKEN

    It also supports the normal Flask website
    session when available.
    """

    from functools import wraps

    @wraps(function)
    def wrapper(*args, **kwargs):

        user = get_token_user()

        if user is None:

            if current_user.is_authenticated:
                user = current_user

        if user is None:

            return jsonify({
                "success": False,
                "error": "authentication_required",
                "message": "Please login to access this API."
            }), 401

        return function(user, *args, **kwargs)

    return wrapper


# ============================================================
# API STATUS
# ============================================================

@api_bp.route("/status", methods=["GET"])
def status():

    return jsonify({
        "success": True,
        "application": "StormGuardAI",
        "version": "1.0.0",
        "status": "online",
        "message": "StormGuardAI API is running"
    })


# ============================================================
# MOBILE LOGIN
# ============================================================

@api_bp.route("/login", methods=["POST"])
def api_login():

    data = request.get_json(silent=True) or {}

    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))

    if not email or not password:

        return jsonify({
            "success": False,
            "error": "missing_credentials",
            "message": "Email and password are required."
        }), 400

    user = User.query.filter_by(
        email=email
    ).first()

    if user is None or not user.check_password(password):

        return jsonify({
            "success": False,
            "error": "invalid_credentials",
            "message": "Invalid email or password."
        }), 401

    token = create_api_token(user.id)

    return jsonify({

        "success": True,

        "message": "Login successful.",

        "token": token,

        "expires_in": TOKEN_MAX_AGE,

        "user": {
            "id": user.id,
            "name": user.full_name,
            "email": user.email,
            "role": user.role
        }

    })


# ============================================================
# CURRENT USER
# ============================================================

@api_bp.route("/me", methods=["GET"])
@mobile_auth_required
def me(user):

    return jsonify({

        "success": True,

        "user": {
            "id": user.id,
            "name": user.full_name,
            "email": user.email,
            "role": user.role,
            "created_at": (
                user.created_at.isoformat()
                if user.created_at
                else None
            )
        }

    })


# ============================================================
# WEATHER
# ============================================================

@api_bp.route("/weather", methods=["GET"])
@mobile_auth_required
def weather(user):

    weather_data = (
        WeatherData.query
        .filter_by(user_id=user.id)
        .order_by(
            WeatherData.fetched_at.desc()
        )
        .first()
    )

    if weather_data is None:

        return jsonify({

            "success": False,

            "message": "No weather data available."

        }), 404

    return jsonify({

        "success": True,

        "weather": {

            "id": weather_data.id,

            "location": weather_data.location_name,

            "latitude": weather_data.latitude,

            "longitude": weather_data.longitude,

            "temperature": weather_data.temperature,

            "humidity": weather_data.humidity,

            "rainfall": weather_data.rainfall,

            "wind_speed": weather_data.wind_speed,

            "pressure": weather_data.pressure,

            "condition": weather_data.condition,

            "fetched_at": (
                weather_data.fetched_at.isoformat()
                if weather_data.fetched_at
                else None
            )
        }

    })


# ============================================================
# LATEST AI FLOOD RISK
# ============================================================

@api_bp.route("/risk", methods=["GET"])
@mobile_auth_required
def risk(user):

    prediction = (
        Prediction.query
        .filter_by(user_id=user.id)
        .order_by(
            Prediction.created_at.desc()
        )
        .first()
    )

    if prediction is None:

        return jsonify({

            "success": False,

            "message": "No AI prediction available."

        }), 404

    return jsonify({

        "success": True,

        "prediction": {

            "id": prediction.id,

            "location": prediction.location_name,

            "risk_percentage": prediction.risk_percentage,

            "risk_level": prediction.risk_level,

            "model": prediction.model_name,

            "created_at": (
                prediction.created_at.isoformat()
                if prediction.created_at
                else None
            )

        }

    })


# ============================================================
# ALERTS
# ============================================================

@api_bp.route("/alerts", methods=["GET"])
@mobile_auth_required
def alerts(user):

    alerts_data = (
        Alert.query
        .filter_by(user_id=user.id)
        .order_by(
            Alert.created_at.desc()
        )
        .limit(50)
        .all()
    )

    result = []

    for alert in alerts_data:

        result.append({

            "id": alert.id,

            "title": alert.title,

            "message": alert.message,

            "shelter": alert.shelter_name,

            "emergency_contact": alert.emergency_contact,

            "is_read": bool(alert.is_read),

            "created_at": (
                alert.created_at.isoformat()
                if alert.created_at
                else None
            )

        })

    return jsonify({

        "success": True,

        "count": len(result),

        "alerts": result

    })


# ============================================================
# SEND SOS
# ============================================================

@api_bp.route("/sos", methods=["POST"])
@mobile_auth_required
def create_sos(user):

    data = request.get_json(silent=True) or {}

    latitude = data.get("latitude")
    longitude = data.get("longitude")

    message = str(
        data.get(
            "message",
            "Emergency SOS"
        )
    ).strip()

    if latitude is None or longitude is None:

        return jsonify({

            "success": False,

            "error": "location_required",

            "message": (
                "Latitude and longitude are required."
            )

        }), 400

    try:

        latitude = float(latitude)
        longitude = float(longitude)

    except (TypeError, ValueError):

        return jsonify({

            "success": False,

            "error": "invalid_location",

            "message": "Invalid latitude or longitude."

        }), 400

    if not math.isfinite(latitude) or not (-90 <= latitude <= 90):

        return jsonify({

            "success": False,

            "message": "Latitude must be between -90 and 90."

        }), 400

    if not math.isfinite(longitude) or not (-180 <= longitude <= 180):

        return jsonify({

            "success": False,

            "message": "Longitude must be between -180 and 180."

        }), 400

    if not message:

        message = "Emergency SOS"

    sos = SOSRequest(

        user_id=user.id,

        latitude=latitude,

        longitude=longitude,

        message=message,

        status="Pending"

    )

    db.session.add(sos)

    db.session.commit()

    return jsonify({

        "success": True,

        "message": (
            "Emergency SOS sent successfully."
        ),

        "sos": {

            "id": sos.id,

            "status": sos.status,

            "latitude": sos.latitude,

            "longitude": sos.longitude,

            "message": sos.message,

            "created_at": (
                sos.created_at.isoformat()
                if sos.created_at
                else None
            )

        }

    }), 201


# ============================================================
# SOS STATUS
# ============================================================

@api_bp.route("/sos/<int:sos_id>", methods=["GET"])
@mobile_auth_required
def sos_status(user, sos_id):

    sos = (
        SOSRequest.query
        .filter_by(
            id=sos_id,
            user_id=user.id
        )
        .first()
    )

    if sos is None:

        return jsonify({

            "success": False,

            "message": "SOS request not found."

        }), 404

    return jsonify({

        "success": True,

        "sos": {

            "id": sos.id,

            "status": sos.status,

            "latitude": sos.latitude,

            "longitude": sos.longitude,

            "message": sos.message,

            "created_at": (
                sos.created_at.isoformat()
                if sos.created_at
                else None
            )

        }

    })


# ============================================================
# MY SOS HISTORY
# ============================================================

@api_bp.route("/sos", methods=["GET"])
@mobile_auth_required
def my_sos(user):

    requests = (
        SOSRequest.query
        .filter_by(
            user_id=user.id
        )
        .order_by(
            SOSRequest.created_at.desc()
        )
        .limit(20)
        .all()
    )

    result = []

    for sos in requests:

        result.append({

            "id": sos.id,

            "status": sos.status,

            "latitude": sos.latitude,

            "longitude": sos.longitude,

            "message": sos.message,

            "created_at": (
                sos.created_at.isoformat()
                if sos.created_at
                else None
            )

        })

    return jsonify({

        "success": True,

        "count": len(result),

        "sos_requests": result

    })


# ============================================================
# ACTIVE SHELTERS
# ============================================================

@api_bp.route("/shelters", methods=["GET"])
@mobile_auth_required
def shelters(user):

    shelters_data = (
        Shelter.query
        .filter_by(
            is_active=True
        )
        .all()
    )

    result = []

    for shelter in shelters_data:

        result.append({

            "id": shelter.id,

            "name": shelter.name,

            "address": shelter.address,

            "latitude": shelter.latitude,

            "longitude": shelter.longitude,

            "capacity": shelter.capacity

        })

    return jsonify({

        "success": True,

        "count": len(result),

        "shelters": result

    })


# ============================================================
# SENSOR DATA
# ============================================================

@api_bp.route("/sensors", methods=["GET"])
@mobile_auth_required
def sensors(user):

    sensors_data = (
        SensorReading.query
        .order_by(
            SensorReading.recorded_at.desc()
        )
        .limit(50)
        .all()
    )

    result = []

    for sensor in sensors_data:

        result.append({

            "id": sensor.id,

            "location": sensor.location_name,

            "latitude": sensor.latitude,

            "longitude": sensor.longitude,

            "water_level": sensor.water_level,

            "status": sensor.status,

            "recorded_at": (
                sensor.recorded_at.isoformat()
                if sensor.recorded_at
                else None
            )

        })

    return jsonify({

        "success": True,

        "count": len(result),

        "sensors": result

    })
    # ============================================================
# SAVE USER GPS LOCATION
# ============================================================

@api_bp.route("/location", methods=["POST"])
@mobile_auth_required
def save_user_location(user):

    data = request.get_json(silent=True) or {}

    latitude = data.get("latitude")
    longitude = data.get("longitude")
    accuracy = data.get("accuracy")

    # Validate required coordinates
    if latitude is None or longitude is None:
        return jsonify({
            "success": False,
            "error": "location_required",
            "message": "Latitude and longitude are required."
        }), 400

    try:
        latitude = float(latitude)
        longitude = float(longitude)

        if accuracy is not None:
            accuracy = float(accuracy)

    except (TypeError, ValueError):
        return jsonify({
            "success": False,
            "error": "invalid_location",
            "message": "Invalid location coordinates."
        }), 400

    # Validate coordinate ranges
    if not math.isfinite(latitude) or not (-90 <= latitude <= 90):
        return jsonify({
            "success": False,
            "message": "Latitude must be between -90 and 90."
        }), 400

    if not math.isfinite(longitude) or not (-180 <= longitude <= 180):
        return jsonify({
            "success": False,
            "message": "Longitude must be between -180 and 180."
        }), 400

    if accuracy is not None and (
        not math.isfinite(accuracy) or accuracy < 0
    ):
        return jsonify({
            "success": False,
            "message": "Invalid GPS accuracy."
        }), 400

    # Save the user's latest location
    user.latitude = latitude
    user.longitude = longitude
    user.location_updated_at = datetime.utcnow()
    user.location_source = "browser_gps"

    try:
        db.session.commit()

    except Exception:
        db.session.rollback()

        return jsonify({
            "success": False,
            "message": "Could not save your location."
        }), 500

    return jsonify({
        "success": True,
        "message": "Your location was saved successfully.",
        "location": {
            "latitude": user.latitude,
            "longitude": user.longitude,
            "accuracy": accuracy,
            "updated_at": (
                user.location_updated_at.isoformat()
                if user.location_updated_at
                else None
            ),
            "source": user.location_source
        }
    }), 200
    # ============================================================
# DISASTER INCIDENTS AND TARGETED ALERT RECORDS
# ============================================================

# Only locations updated within this period are considered fresh.
LOCATION_MAX_AGE_HOURS = 24

NEARBY_RADIUS_KM = 50
MAX_ALERT_RADIUS_KM = 100


def haversine_distance_km(lat1, lon1, lat2, lon2):
    """Calculate the great-circle distance between two coordinates."""

    earth_radius_km = 6371.0

    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    delta_lat = lat2 - lat1
    delta_lon = lon2 - lon1

    a = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(delta_lon / 2) ** 2
    )

    # Protect against floating-point rounding errors.
    a = max(0.0, min(1.0, a))

    return 2 * earth_radius_km * math.asin(math.sqrt(a))


def valid_coordinates(latitude, longitude):
    """Check whether coordinates are within valid ranges."""

    return (
        math.isfinite(latitude)
        and math.isfinite(longitude)
        and -90 <= latitude <= 90
        and -180 <= longitude <= 180
    )


def can_manage_disasters(user):
    """Only administrators and disaster-team members can manage incidents."""

    return (user.role or "").strip().lower() in {
        "admin",
        "disaster_team",
    }


def build_incident_delivery_records(incident):
    """
    Create database delivery records for users within 100 km.

    This function does NOT send SMS, push notifications, or alarms.
    """

    now = datetime.utcnow()
    freshness_cutoff = now - timedelta(
        hours=LOCATION_MAX_AGE_HOURS
    )

    users = User.query.filter(
        User.latitude.isnot(None),
        User.longitude.isnot(None),
        User.location_updated_at.isnot(None),
    ).all()

    created_count = 0
    near_count = 0
    outer_count = 0
    skipped_stale = 0
    skipped_invalid = 0

    for recipient in users:

        # Do not use stale locations for emergency targeting.
        if recipient.location_updated_at < freshness_cutoff:
            skipped_stale += 1
            continue

        if not valid_coordinates(
            recipient.latitude,
            recipient.longitude,
        ):
            skipped_invalid += 1
            continue

        distance = haversine_distance_km(
            incident.latitude,
            incident.longitude,
            recipient.latitude,
            recipient.longitude,
        )

        # More than 100 km: no location-based alert.
        if distance > MAX_ALERT_RADIUS_KM:
            continue

        # Prevent duplicate records for the same incident/user.
        existing = DisasterAlertDelivery.query.filter_by(
            incident_id=incident.id,
            user_id=recipient.id,
        ).first()

        if existing:
            continue

        if distance <= NEARBY_RADIUS_KM:
            zone = "0-50km"
            alarm_required = True
            near_count += 1

            # Push is eligible only in the nearby zone.
            push_required = bool(
                recipient.push_alerts_enabled
            )

        else:
            zone = "50-100km"
            alarm_required = False
            push_required = False
            outer_count += 1

        delivery = DisasterAlertDelivery(
            incident_id=incident.id,
            user_id=recipient.id,
            distance_km=round(distance, 2),
            zone=zone,
            alarm_required=alarm_required,
            sms_required=bool(
                recipient.sms_alerts_enabled
            ),
            push_required=push_required,
            sms_status="Pending",
            push_status=(
                "Pending" if push_required else "NotRequired"
            ),
        )

        db.session.add(delivery)
        created_count += 1

    return {
        "delivery_records_created": created_count,
        "users_within_50_km": near_count,
        "users_within_50_to_100_km": outer_count,
        "skipped_stale_locations": skipped_stale,
        "skipped_invalid_locations": skipped_invalid,
    }


# ------------------------------------------------------------
# CREATE DISASTER INCIDENT
# POST /api/disaster-incidents
# ------------------------------------------------------------

@api_bp.route(
    "/disaster-incidents",
    methods=["POST"],
)
@mobile_auth_required
def create_disaster_incident(user):

    if not can_manage_disasters(user):
        return jsonify({
            "success": False,
            "error": "permission_denied",
            "message": (
                "Only admin and disaster_team users "
                "can create disaster incidents."
            ),
        }), 403

    data = request.get_json(silent=True) or {}

    title = str(data.get("title", "")).strip()
    disaster_type = str(
        data.get("disaster_type", "")
    ).strip()
    description = str(
        data.get("description", "")
    ).strip()
    location_name = str(
        data.get("location_name", "")
    ).strip()

    if not title or not disaster_type:
        return jsonify({
            "success": False,
            "error": "missing_fields",
            "message": (
                "Title and disaster_type are required."
            ),
        }), 400

    if len(title) > 255 or len(disaster_type) > 80:
        return jsonify({
            "success": False,
            "message": "Title or disaster type is too long.",
        }), 400

    if len(description) > 10000:
        return jsonify({
            "success": False,
            "message": "Description is too long.",
        }), 400

    if len(location_name) > 255:
        return jsonify({
            "success": False,
            "message": "Location name is too long.",
        }), 400

    try:
        latitude = float(data.get("latitude"))
        longitude = float(data.get("longitude"))
    except (TypeError, ValueError):
        return jsonify({
            "success": False,
            "error": "invalid_location",
            "message": (
                "Valid latitude and longitude are required."
            ),
        }), 400

    if not valid_coordinates(latitude, longitude):
        return jsonify({
            "success": False,
            "error": "invalid_location",
            "message": "Coordinates are outside valid ranges.",
        }), 400

    severity = str(
        data.get("severity", "High")
    ).strip().title()

    if severity not in {"High", "Critical"}:
        return jsonify({
            "success": False,
            "error": "invalid_severity",
            "message": "Severity must be High or Critical.",
        }), 400

    incident = DisasterIncident(
        title=title,
        disaster_type=disaster_type,
        description=description or None,
        latitude=latitude,
        longitude=longitude,
        location_name=location_name or None,
        severity=severity,
        status="Active",
        created_by=user.id,
    )

    try:
        db.session.add(incident)
        db.session.flush()

        # Save targeting records in the same transaction.
        targeting_summary = (
            build_incident_delivery_records(incident)
        )

        db.session.commit()

    except Exception:
        db.session.rollback()

        current_app.logger.exception(
            "Failed to create disaster incident"
        )

        return jsonify({
            "success": False,
            "message": (
                "Could not create the incident. "
                "Check the server logs."
            ),
        }), 500

    return jsonify({
        "success": True,
        "message": (
            "Incident created and alert targets recorded. "
            "No external notifications have been sent."
        ),
        "incident": {
            "id": incident.id,
            "title": incident.title,
            "disaster_type": incident.disaster_type,
            "description": incident.description,
            "latitude": incident.latitude,
            "longitude": incident.longitude,
            "location_name": incident.location_name,
            "severity": incident.severity,
            "status": incident.status,
            "created_at": (
                incident.created_at.isoformat()
                if incident.created_at
                else None
            ),
        },
        "targeting": targeting_summary,
        "notifications_sent": False,
    }), 201


# ------------------------------------------------------------
# LIST ACTIVE DISASTER INCIDENTS
# GET /api/disaster-incidents
# ------------------------------------------------------------

@api_bp.route(
    "/disaster-incidents",
    methods=["GET"],
)
@mobile_auth_required
def list_disaster_incidents(user):

    incidents = (
        DisasterIncident.query
        .filter_by(status="Active")
        .order_by(DisasterIncident.created_at.desc())
        .limit(100)
        .all()
    )

    result = []

    for incident in incidents:
        result.append({
            "id": incident.id,
            "title": incident.title,
            "disaster_type": incident.disaster_type,
            "description": incident.description,
            "latitude": incident.latitude,
            "longitude": incident.longitude,
            "location_name": incident.location_name,
            "severity": incident.severity,
            "status": incident.status,
            "created_at": (
                incident.created_at.isoformat()
                if incident.created_at
                else None
            ),
        })

    return jsonify({
        "success": True,
        "count": len(result),
        "incidents": result,
    }), 200
