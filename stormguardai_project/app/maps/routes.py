from flask import Blueprint, render_template
from flask_login import login_required
from app.services.location_service import get_browser_location_placeholder, get_nearby_shelters_placeholder

maps_bp = Blueprint("maps", __name__)

@maps_bp.route("/")
@login_required
def map_view():
    loc = get_browser_location_placeholder()
    shelters = get_nearby_shelters_placeholder(loc["lat"], loc["lon"])
    return render_template("maps.html", location=loc, shelters=shelters)
