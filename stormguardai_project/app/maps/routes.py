from flask import Blueprint, render_template
from flask_login import login_required, current_user

from app.models import (
    Shelter,
    SensorReading,
    SOSRequest,
    Prediction,
    WeatherData,
)

# ============================================================
# MAPS BLUEPRINT
# ============================================================

maps_bp = Blueprint("maps", __name__)


# ============================================================
# MAP PAGE
# ============================================================

@maps_bp.route("/")
@login_required
def map_view():

    # --------------------------------------------------------
    # VERIFIED ACTIVE SHELTERS
    # --------------------------------------------------------

    shelters = Shelter.query.filter_by(
        is_active=True
    ).all()

    shelter_data = []

    for shelter in shelters:

        shelter_data.append({
            "id": shelter.id,
            "name": shelter.name,
            "address": shelter.address,
            "lat": shelter.latitude,
            "lon": shelter.longitude,
            "capacity": shelter.capacity,
        })


    # --------------------------------------------------------
    # LATEST SENSOR READINGS
    # --------------------------------------------------------

    sensors = SensorReading.query.order_by(
        SensorReading.recorded_at.desc()
    ).limit(50).all()

    sensor_data = []

    for sensor in sensors:

        sensor_data.append({
            "id": sensor.id,
            "name": sensor.location_name,
            "lat": sensor.latitude,
            "lon": sensor.longitude,
            "water_level": sensor.water_level,
            "status": sensor.status,
            "recorded_at": (
                sensor.recorded_at.strftime("%d %b %Y, %I:%M %p")
                if sensor.recorded_at
                else "Unknown"
            ),
        })


    # --------------------------------------------------------
    # CURRENT USER'S SOS REQUESTS
    #
    # We only show the logged-in user's SOS requests here.
    # This avoids exposing another citizen's exact location.
    # --------------------------------------------------------

    sos_requests = SOSRequest.query.filter_by(
        user_id=current_user.id
    ).order_by(
        SOSRequest.created_at.desc()
    ).limit(20).all()

    sos_data = []

    for sos in sos_requests:

        sos_data.append({
            "id": sos.id,
            "lat": sos.latitude,
            "lon": sos.longitude,
            "message": sos.message,
            "status": sos.status,
            "created_at": (
                sos.created_at.strftime("%d %b %Y, %I:%M %p")
                if sos.created_at
                else "Unknown"
            ),
        })


    # --------------------------------------------------------
    # LATEST WEATHER + AI PREDICTION
    #
    # Prediction itself doesn't contain coordinates.
    # We get coordinates from its related WeatherData row.
    # --------------------------------------------------------

    latest_prediction = Prediction.query.filter_by(
        user_id=current_user.id
    ).order_by(
        Prediction.created_at.desc()
    ).first()

    risk_location = None

    if latest_prediction:

        weather = WeatherData.query.filter_by(
            id=latest_prediction.weather_data_id
        ).first()

        if weather:

            risk_location = {
                "lat": weather.latitude,
                "lon": weather.longitude,
                "risk_percentage": latest_prediction.risk_percentage,
                "risk_level": latest_prediction.risk_level,
                "location_name": weather.location_name,
                "temperature": weather.temperature,
                "rainfall": weather.rainfall,
                "humidity": weather.humidity,
                "wind_speed": weather.wind_speed,
                "pressure": weather.pressure,
                "condition": weather.condition,
            }


    # --------------------------------------------------------
    # SEND REAL DATABASE DATA TO MAP
    # --------------------------------------------------------

    return render_template(
        "maps.html",

        shelters=shelter_data,

        sensors=sensor_data,

        sos_requests=sos_data,

        risk_location=risk_location,
    )