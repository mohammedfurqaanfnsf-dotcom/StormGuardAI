from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models import UserReport
from werkzeug.utils import secure_filename
import os
from app import create_app

reports_bp = Blueprint("reports", __name__)

@reports_bp.route("/", methods=["GET", "POST"])
@login_required
def report_disaster():
    if request.method == "POST":
        location_name = request.form.get("location_name", "").strip()
        description = request.form.get("description", "").strip()
        file = request.files.get("image")
        image_path = None

        if file and file.filename:
            filename = secure_filename(file.filename)
            upload_dir = create_app().config["UPLOAD_FOLDER"]
            os.makedirs(upload_dir, exist_ok=True)
            full_path = os.path.join(upload_dir, filename)
            file.save(full_path)
            image_path = f"uploads/{filename}"

        report = UserReport(
            user_id=current_user.id,
            location_name=location_name,
            image_path=image_path,
            description=description,
        )
        db.session.add(report)
        db.session.commit()
        flash("Report submitted successfully.", "success")
        return redirect(url_for("dashboard.user_dashboard"))
    return render_template("report_form.html")
