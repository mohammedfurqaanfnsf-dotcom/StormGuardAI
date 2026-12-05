"""
StormGuardAI - Prediction Service

Flow:

Live Weather
     ↓
Flood Risk ML Model
     ↓
Prediction
     ↓
Database
     ↓
Alert Engine
     ↓
Dashboard
"""

from typing import Optional

from app import db
from app.models import Prediction, Alert

from app.ml.model import FloodRiskModel


# ============================================================
# AI MODEL
# ============================================================

flood_model = FloodRiskModel()


# ============================================================
# GENERATE AI PREDICTION
# ============================================================

def generate_prediction(
    temperature: float,
    humidity: float,
    rainfall: float,
    wind_speed: float,
    pressure: float,
):
    """
    Generate flood-risk prediction using the Random Forest model.
    """

    return flood_model.predict(
        temperature=temperature,
        humidity=humidity,
        rainfall=rainfall,
        wind_speed=wind_speed,
        pressure=pressure,
    )


# ============================================================
# SAVE PREDICTION
# ============================================================

def save_prediction(
    user_id: int,
    location_name: str,
    weather_data_id: Optional[int],
    prediction,
):
    """
    Save generated prediction to database.
    """

    record = Prediction(
        user_id=user_id,
        weather_data_id=weather_data_id,
        location_name=location_name,
        risk_percentage=float(
            prediction.risk_percentage
        ),
        risk_level=str(
            prediction.risk_level
        ),
        model_name="StormGuardAI Random Forest",
    )

    db.session.add(record)

    db.session.commit()

    return record


# ============================================================
# GENERATE + SAVE
# ============================================================

def predict_and_save(
    user_id: int,
    location_name: str,
    weather_data_id: Optional[int],
    temperature: float,
    humidity: float,
    rainfall: float,
    wind_speed: float,
    pressure: float,
):
    """
    Generate prediction and save it.
    """

    prediction = generate_prediction(
        temperature=temperature,
        humidity=humidity,
        rainfall=rainfall,
        wind_speed=wind_speed,
        pressure=pressure,
    )

    record = save_prediction(
        user_id=user_id,
        location_name=location_name,
        weather_data_id=weather_data_id,
        prediction=prediction,
    )

    return prediction, record


# ============================================================
# ALERT ENGINE
# ============================================================

def generate_alert_if_needed(
    user_id: int,
    prediction,
    location_name: str = "Current Location",
):
    """
    Automatically create an emergency alert when
    the AI predicts Medium or High flood risk.

    Low risk:
        No alert.

    Medium risk:
        Warning alert.

    High risk:
        Critical emergency alert.
    """

    risk_level = str(
        prediction.risk_level
    ).lower()

    risk_percentage = float(
        prediction.risk_percentage
    )

    # --------------------------------------------------------
    # LOW RISK
    # --------------------------------------------------------

    if risk_level == "low":
        return None

    # --------------------------------------------------------
    # MEDIUM RISK
    # --------------------------------------------------------

    if risk_level == "medium":

        title = "⚠️ Flood Risk Warning"

        message = (
            f"StormGuardAI detected a MEDIUM flood risk "
            f"of {risk_percentage:.1f}% at "
            f"{location_name}. "
            f"Please monitor weather conditions and "
            f"follow local safety instructions."
        )

    # --------------------------------------------------------
    # HIGH RISK
    # --------------------------------------------------------

    else:

        title = "🚨 HIGH FLOOD RISK"

        message = (
            f"StormGuardAI detected a HIGH flood risk "
            f"of {risk_percentage:.1f}% at "
            f"{location_name}. "
            f"Prepare for possible flooding and "
            f"move to a safe location if authorities "
            f"issue an evacuation warning."
        )

    # --------------------------------------------------------
    # CREATE ALERT
    # --------------------------------------------------------

    alert = Alert(
        user_id=user_id,
        title=title,
        message=message,
        shelter_name=None,
        emergency_contact=None,
        is_read=False,
    )

    db.session.add(alert)

    db.session.commit()

    return alert


# ============================================================
# DELETE PREDICTION
# ============================================================

def delete_prediction(
    prediction_id: int,
    user_id: Optional[int] = None,
):
    """
    Delete a prediction safely.
    """

    query = Prediction.query.filter_by(
        id=prediction_id
    )

    if user_id is not None:

        query = query.filter_by(
            user_id=user_id
        )

    prediction = query.first()

    if prediction is None:
        return False

    db.session.delete(
        prediction
    )

    db.session.commit()

    return True


# ============================================================
# USER PREDICTION HISTORY
# ============================================================

def get_user_predictions(
    user_id: int,
    limit: int = 20,
):
    """
    Return latest predictions for a user.
    """

    return (
        Prediction.query
        .filter_by(
            user_id=user_id
        )
        .order_by(
            Prediction.created_at.desc()
        )
        .limit(limit)
        .all()
    )


# ============================================================
# LATEST PREDICTION
# ============================================================

def get_latest_prediction(
    user_id: int,
):
    """
    Return latest prediction for a user.
    """

    return (
        Prediction.query
        .filter_by(
            user_id=user_id
        )
        .order_by(
            Prediction.created_at.desc()
        )
        .first()
    )