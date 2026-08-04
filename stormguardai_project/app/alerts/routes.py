from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.models import Alert

alerts_bp = Blueprint("alerts", __name__)

@alerts_bp.route("/")
@login_required
def alert_list():
    alerts = Alert.query.filter_by(user_id=current_user.id).order_by(Alert.created_at.desc()).all()
    return render_template("alerts.html", alerts=alerts)
