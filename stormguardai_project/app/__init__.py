from flask import Flask
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from dotenv import load_dotenv
import os


# ============================================================
# DATABASE
# ============================================================

db = SQLAlchemy()


# ============================================================
# WEB LOGIN MANAGER
# ============================================================

login_manager = LoginManager()
login_manager.login_view = "auth.login"


@login_manager.user_loader
def load_user(user_id):
    from app.models import User

    try:
        return db.session.get(User, int(user_id))
    except (ValueError, TypeError):
        return None

# ============================================================
# JWT MANAGER
# ============================================================

jwt = JWTManager()


# ============================================================
# CREATE APPLICATION
# ============================================================

def create_app():

    # --------------------------------------------------------
    # PROJECT ROOT
    # --------------------------------------------------------

    BASE_DIR = os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )

    # --------------------------------------------------------
    # ENVIRONMENT
    # --------------------------------------------------------

    ENV_FILE = os.path.join(
        BASE_DIR,
        "api.env"
    )

    load_dotenv(ENV_FILE)

    # --------------------------------------------------------
    # FLASK APP
    # --------------------------------------------------------

    app = Flask(__name__)

    # --------------------------------------------------------
    # SECRET KEY
    # --------------------------------------------------------

    secret_key = os.getenv("SECRET_KEY")
    if not secret_key:
        raise RuntimeError(
            "SECRET_KEY must be configured in api.env or the process environment."
        )
    app.config["SECRET_KEY"] = secret_key

    # --------------------------------------------------------
    # DATABASE
    # --------------------------------------------------------

    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
        "DATABASE_URL",
        "sqlite:///stormguardai.db"
    )

    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024

    # --------------------------------------------------------
    # JWT CONFIGURATION
    # --------------------------------------------------------

    app.config["JWT_SECRET_KEY"] = os.getenv(
        "JWT_SECRET_KEY",
        app.config["SECRET_KEY"]
    )

    # Token location for the mobile application.
    #
    # The Android/iOS application will send:
    #
    # Authorization: Bearer <token>
    #
    app.config["JWT_TOKEN_LOCATION"] = ["headers"]

    # --------------------------------------------------------
    # UPLOAD DIRECTORY
    # --------------------------------------------------------

    app.config["UPLOAD_FOLDER"] = os.path.join(
        app.root_path,
        "static",
        "uploads"
    )

    os.makedirs(
        app.config["UPLOAD_FOLDER"],
        exist_ok=True
    )

    # --------------------------------------------------------
    # INITIALIZE EXTENSIONS
    # --------------------------------------------------------

    db.init_app(app)

    login_manager.init_app(app)

    jwt.init_app(app)

    # --------------------------------------------------------
    # IMPORT BLUEPRINTS
    # --------------------------------------------------------

    from .auth.routes import auth_bp
    from .dashboard.routes import dashboard_bp
    from .maps.routes import maps_bp
    from .alerts.routes import alerts_bp
    from .reports.routes import reports_bp
    from .main.routes import main_bp
    from .api.routes import api_bp

    # --------------------------------------------------------
    # REGISTER BLUEPRINTS
    # --------------------------------------------------------

    app.register_blueprint(api_bp)

    app.register_blueprint(
        auth_bp,
        url_prefix="/auth"
    )

    app.register_blueprint(
        dashboard_bp,
        url_prefix="/dashboard"
    )

    app.register_blueprint(
        maps_bp,
        url_prefix="/maps"
    )

    app.register_blueprint(
        alerts_bp,
        url_prefix="/alerts"
    )

    app.register_blueprint(
        reports_bp,
        url_prefix="/reports"
    )

    app.register_blueprint(main_bp)

    # --------------------------------------------------------
    # DATABASE TABLES
    # --------------------------------------------------------

    from . import models

    with app.app_context():
        db.create_all()

    # --------------------------------------------------------
    # RETURN APP
    # --------------------------------------------------------

    return app
