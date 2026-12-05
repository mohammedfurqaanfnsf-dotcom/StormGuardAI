# StormGuardAI

**AI-Powered Hyperlocal Disaster Prediction & Early Warning System**

StormGuardAI is a Flask web application with a mobile-friendly PWA interface. It combines user-provided browser location, live OpenWeather data, a saved Random Forest flood-risk model, incident targeting records, maps, reports, and SOS workflows. It is a college demonstration project, not an official emergency warning service.

## Features

- Account registration, login, role-aware command center, and mobile token API
- Browser GPS location capture and persistence
- Live weather lookup when `OPENWEATHER_API_KEY` is configured
- Flood-risk predictions from the checked-in `app/ml/stormguard_rf_model.joblib`
- Shelter and activity maps, user reports, alerts, and SOS requests
- Admin/disaster-team incident creation with fresh-location targeting records
- Installable PWA shell with offline cached landing page and static assets

## Architecture

The browser templates, CSS, JavaScript, manifest, and service worker live in `app/templates` and `app/static`. Flask blueprints provide authentication, dashboard, maps, reports, and JSON API routes. SQLAlchemy models cover users, weather, predictions, alerts, reports, SOS, incidents, and delivery targeting. Weather is fetched through `app/services/weather_service.py`; the model interface is in `app/ml/model.py`. See [docs/architecture.md](docs/architecture.md).

Weather, GPS, and map display have working browser/provider flows. IoT, satellite, drone, cell tower, SMS, Firebase, and offline map service modules are interfaces only; they do not connect to those providers. Disaster alert creation records eligible targets but does not send SMS or push notifications.

## Requirements and setup

Use Python 3.11 for the pinned dependencies in `requirements.txt` (newer Python versions may not have compatible wheels for every pinned scientific package).

```powershell
cd C:\Users\Furqaan\Downloads\stormguardai_project
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

The app loads configuration from the root `api.env` file or the process environment. Configure `SECRET_KEY`, `JWT_SECRET_KEY`, and `DATABASE_URL`; set `OPENWEATHER_API_KEY` to enable real weather retrieval. Do not commit real credentials. With no `DATABASE_URL`, the app uses SQLite at Flask's instance path (`instance/stormguardai.db`). For MySQL, set a SQLAlchemy URI using the installed PyMySQL driver. The app calls `db.create_all()` to create missing tables; it does not drop or reset existing tables. Back up the database before schema changes.

## Run

```powershell
python run.py
```

Open `http://localhost:5000`. Browser geolocation requires localhost or a secure HTTPS origin and explicit browser permission. Register a regular account for citizen flows. A pre-existing account with role `admin` or `disaster_team` is required for command-center and incident management; registration intentionally cannot assign privileged roles.

## PWA and mobile

The web manifest is `app/static/manifest.json`; install icons are under `app/static/icons/`; `/service-worker.js` serves the root-scoped worker. For installation over a network, expose the local app through an HTTPS development tunnel:

```powershell
cloudflared tunnel --url http://localhost:5000
```

Use the generated HTTPS URL on the phone, then choose the browser's **Install app** or **Add to Home Screen** action. The temporary tunnel address is not stored in the application. The service worker caches the landing page and static shell; authenticated pages and API actions still need the backend online.

## Demo sequence

1. Open the landing page and register/log in as a citizen.
2. Allow location on the dashboard and check the saved-location status.
3. Refresh weather/risk (requires working provider credentials and internet).
4. Open the map and report form; inspect alerts and SOS without triggering a real external dispatch.
5. Sign in using an existing disaster-team account to show the command center and create an incident through the authenticated API.
6. Show the manifest/install flow from an HTTPS origin; briefly demonstrate the cached landing page offline.

## Machine-learning limits

The checked-in model is loaded as an artifact. If it is absent or incompatible, predictions fail with a controlled error; the application no longer silently trains and presents a synthetic fallback as an operational prediction. The repository includes synthetic-data training code for explicit development use. Model performance is not validated against real disaster outcomes; do not present it as a calibrated or government-grade forecasting system.

## Future improvements

Replace demo model data with verified historical observations, connect authoritative disaster and sensor feeds, integrate real notification providers with consent and delivery tracking, add database migrations, and deploy behind managed HTTPS with production secrets and monitoring.
