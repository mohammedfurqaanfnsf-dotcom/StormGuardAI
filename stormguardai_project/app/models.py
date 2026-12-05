from flask_login import UserMixin
from datetime import datetime
from . import db, login_manager
from werkzeug.security import generate_password_hash, check_password_hash

class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(
        db.String(120),
        unique=True,
        nullable=False,
        index=True
    )
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default="user")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Saved / last known location
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    location_updated_at = db.Column(db.DateTime, nullable=True)
    location_source = db.Column(db.String(20), nullable=True)

    # User contact and alert preferences
    phone_number = db.Column(db.String(30), nullable=True)
    sms_alerts_enabled = db.Column(db.Boolean, default=True)
    push_alerts_enabled = db.Column(db.Boolean, default=True)

    weather_data = db.relationship(
        "WeatherData",
        backref="user",
        lazy=True
    )
    predictions = db.relationship(
        "Prediction",
        backref="user",
        lazy=True
    )
    alerts = db.relationship(
        "Alert",
        backref="user",
        lazy=True
    )
    reports = db.relationship(
        "UserReport",
        backref="user",
        lazy=True
    )

    def set_password(self, password: str):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

class WeatherData(db.Model):
    __tablename__ = "weather_data"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    location_name = db.Column(db.String(255), nullable=False)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    temperature = db.Column(db.Float, nullable=False)
    humidity = db.Column(db.Float, nullable=False)
    rainfall = db.Column(db.Float, nullable=False)
    wind_speed = db.Column(db.Float, nullable=False)
    pressure = db.Column(db.Float, nullable=False)
    condition = db.Column(db.String(120), nullable=False)
    fetched_at = db.Column(db.DateTime, default=datetime.utcnow)

class Prediction(db.Model):
    __tablename__ = "predictions"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    weather_data_id = db.Column(db.Integer, db.ForeignKey("weather_data.id"), nullable=True)
    location_name = db.Column(db.String(255), nullable=False)
    risk_percentage = db.Column(db.Float, nullable=False)
    risk_level = db.Column(db.String(20), nullable=False)
    model_name = db.Column(db.String(80), default="RandomForest")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Alert(db.Model):
    __tablename__ = "alerts"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    prediction_id = db.Column(db.Integer, db.ForeignKey("predictions.id"), nullable=True)
    title = db.Column(db.String(255), nullable=False)
    message = db.Column(db.Text, nullable=False)
    shelter_name = db.Column(db.String(255), nullable=True)
    emergency_contact = db.Column(db.String(120), nullable=True)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Shelter(db.Model):
    __tablename__ = "shelters"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    address = db.Column(db.String(255), nullable=False)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    capacity = db.Column(db.Integer, nullable=True)
    is_active = db.Column(db.Boolean, default=True)

class UserReport(db.Model):
    __tablename__ = "user_reports"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    location_name = db.Column(db.String(255), nullable=False)
    image_path = db.Column(db.String(255), nullable=True)
    description = db.Column(db.Text, nullable=False)
    report_date = db.Column(db.DateTime, default=datetime.utcnow)

class EmergencyContact(db.Model):
    __tablename__ = "emergency_contacts"
    id = db.Column(db.Integer, primary_key=True)
    label = db.Column(db.String(120), nullable=False)
    phone_number = db.Column(db.String(30), nullable=False)
    is_active = db.Column(db.Boolean, default=True)

class AlertHistory(db.Model):
    __tablename__ = "alert_history"
    id = db.Column(db.Integer, primary_key=True)
    alert_type = db.Column(db.String(80), nullable=False)
    details = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class ApiLog(db.Model):
    __tablename__ = "api_logs"
    id = db.Column(db.Integer, primary_key=True)
    source = db.Column(db.String(80), nullable=False)
    endpoint = db.Column(db.String(255), nullable=False)
    status_code = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
class SensorReading(db.Model):
    __tablename__ = "sensor_readings"

    id = db.Column(db.Integer, primary_key=True)
    location_name = db.Column(db.String(255), nullable=False)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    water_level = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default="Online")
    recorded_at = db.Column(db.DateTime, default=datetime.utcnow)
class SOSRequest(db.Model):
    __tablename__ = "sos_requests"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)

    message = db.Column(db.Text, default="Emergency SOS")

    status = db.Column(db.String(20), default="Pending")

    created_at = db.Column(db.DateTime, default=datetime.utcnow) 

class DisasterIncident(db.Model):
    __tablename__ = "disaster_incidents"

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(255), nullable=False)
    disaster_type = db.Column(db.String(80), nullable=False)
    description = db.Column(db.Text, nullable=True)

    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    location_name = db.Column(db.String(255), nullable=True)

    severity = db.Column(db.String(20), default="High")
    status = db.Column(db.String(20), default="Active")

    created_by = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )
    resolved_at = db.Column(db.DateTime, nullable=True)
class DisasterAlertDelivery(db.Model):
    __tablename__ = "disaster_alert_deliveries"

    id = db.Column(db.Integer, primary_key=True)

    incident_id = db.Column(
        db.Integer,
        db.ForeignKey("disaster_incidents.id"),
        nullable=False
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    distance_km = db.Column(db.Float, nullable=False)
    zone = db.Column(db.String(20), nullable=False)

    alarm_required = db.Column(db.Boolean, default=False)
    sms_required = db.Column(db.Boolean, default=False)
    push_required = db.Column(db.Boolean, default=False)

    sms_status = db.Column(db.String(20), default="Pending")
    push_status = db.Column(db.String(20), default="Pending")

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint(
            "incident_id",
            "user_id",
            name="unique_incident_user_alert"
        ),
    )