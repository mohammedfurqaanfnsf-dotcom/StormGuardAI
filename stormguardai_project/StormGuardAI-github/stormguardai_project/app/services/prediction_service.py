from app import db
from app.models import Prediction, Alert, Shelter, EmergencyContact

def save_prediction(user_id, weather_data_id, location_name, result, model_name="RandomForest"):
    prediction = Prediction(
        user_id=user_id,
        weather_data_id=weather_data_id,
        location_name=location_name,
        risk_percentage=result.risk_percentage,
        risk_level=result.risk_level,
        model_name=model_name,
    )
    db.session.add(prediction)
    db.session.commit()
    return prediction

def generate_alert_if_needed(user_id, prediction):
    if prediction.risk_level == "Low":
        return None

    shelter = Shelter.query.filter_by(is_active=True).first()
    contact = EmergencyContact.query.filter_by(is_active=True).first()

    message_lines = [
        f"Risk Level: {prediction.risk_level}",
        "⚠ Heavy Rain Warning",
        "⚠ Flash Flood Warning",
        "Follow local authority instructions immediately.",
    ]
    if shelter:
        message_lines.append(f"Nearest Shelter: {shelter.name} - {shelter.address}")
    if contact:
        message_lines.append(f"Emergency Contact: {contact.label} ({contact.phone_number})")

    alert = Alert(
        user_id=user_id,
        prediction_id=prediction.id,
        title="Emergency Weather Alert",
        message="
".join(message_lines),
        shelter_name=shelter.name if shelter else "Not available",
        emergency_contact=contact.phone_number if contact else "Not available",
    )
    db.session.add(alert)
    db.session.commit()
    return alert
