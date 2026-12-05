# StormGuardAI presentation readiness report

**Review date:** 7 October 2026  
**Status:** Source and PWA issues addressed; runtime verification is blocked in this workspace because no Python executable is installed or discoverable.

## A. What was already working

- Flask app factory, blueprints, Flask-Login user loader, SQLAlchemy models, and non-destructive `create_all()` initialization.
- Registration/login, citizen and command-center dashboards, reports, maps, SOS routes, JSON API, location storage, and the trained-model artifact are present in the source tree.
- GPS requests use high accuracy, a 15-second timeout, and no cached location. Incident targeting has a 24-hour freshness window, 50 km nearby zone, 100 km maximum radius, and a database uniqueness constraint.

## B–C. Fixes and improvements

- Fixed the weather refresh prediction-save argument order.
- Deferred ML artifact loading until a prediction is requested. Missing or incompatible model files now return a controlled error instead of starting synthetic model training behind the user’s back.
- Hardened GPS and weather coordinate validation against `NaN` and infinity; weather responses are checked for required, finite measurements and errors no longer expose request details.
- Required a configured Flask secret key instead of using a known development fallback. Added the Flask-JWT-Extended package required by the app factory.
- Rebuilt the empty icon file and added correctly sized 192 px and 512 px PWA icons. Updated manifest metadata, Apple touch icon, service-worker URL, and cache behavior. The worker only removes this app’s old caches and leaves API/non-GET/cross-origin requests alone.
- Added the missing SOS details template.
- Removed the report-upload route's nested app creation, added required report-field and image-extension checks, unique upload names, and an 8 MB request limit.
- Replaced outdated setup claims (including simulated weather fallback and `.env.example`) with the actual setup, SQLite default, provider limits, PWA behavior, and demo steps.
- Expanded the architecture document to distinguish current integrations from future interfaces.

## D–J. Verification status

| Area | Result |
|---|---|
| Source review | Routes, models, services, templates, PWA files, requirements, docs, and checked-in model presence reviewed. |
| Runtime/import/Flask route tests | Not run: `python`, `python3`, `py`, Node, and project virtual environments are unavailable in this workspace. |
| Syntax and template rendering | Not run for the same reason. |
| Browser GPS / weather / map / SOS end-to-end | Not run; requires the running server, browser, GPS permission, internet, and provider configuration. |
| Disaster authorization and targeting | Source reviewed. Eligibility and radius logic are present; delivery records are created, external messages are not sent. |
| PWA assets | Manifest JSON parsed; referenced PNG files opened successfully and verified at 192×192 and 512×512 (the legacy `icon1.png` is also a valid 192×192 PNG). |
| ML | Model artifact is present in the repository. Loading and inference were not executable here. Model provenance/performance is not verified against real disaster outcomes. |
| Mobile layout | Responsive viewport and existing mobile-oriented templates/styles reviewed; no device/browser visual test was possible. |

## K. Known limitations

- Python/runtime checks remain outstanding. Use Python 3.11 and install `requirements.txt` before the presentation.
- Live weather depends on the OpenWeather key, provider availability, and network access. No synthetic weather fallback is used.
- The classifier is a demonstration model and is not validated/calibrated for real emergency decisions.
- SMS, push, Firebase, real IoT, satellite, drone, cell-tower, and offline map integrations are placeholders. Incident targeting records do not dispatch notifications.
- The user interface does not currently expose a web form for incident creation; the authenticated incident API is available for an authorized client/demo.
- HTTPS tunnel, GPS permissions, browser install prompt, and map/CDN availability must be verified on the presentation network/device.
- `db.create_all()` does not migrate existing schemas. Back up the database before any schema evolution.

## L. Future improvements

Adopt managed HTTPS and secret storage; add migrations, CSRF protection/rate limiting, privacy retention controls for exact coordinates, provider delivery integrations, verified datasets/model evaluation, and automated browser/API tests.

## M–N. Commands

Run in PowerShell from the project directory (Python 3.11):

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python run.py
```

In a second terminal, for a temporary HTTPS development URL:

```powershell
cloudflared tunnel --url http://localhost:5000
```

Do not hard-code the temporary URL; use the URL printed by `cloudflared` on the phone.

## O. Presentation demo sequence

1. Start Flask and confirm the landing page opens locally.
2. Register a citizen account, log in, allow GPS, and show location status.
3. If the weather provider and network work, refresh weather/risk and show the map.
4. Demonstrate report and SOS submission as database-backed demo flows; avoid describing them as external dispatch.
5. Log in with an already provisioned `admin`/`disaster_team` account to show command center. Show incident targeting through the authorized API; explain that it records targets only.
6. Open the temporary HTTPS address on a phone, install/add to home screen, and show the app shell.

**Presentation safeguard:** Do not edit `api.env`, delete or replace either database, retrain/replace the model, or change role records immediately before presenting. Keep a database backup and confirm the secret/provider settings are available in the local environment without displaying them.
