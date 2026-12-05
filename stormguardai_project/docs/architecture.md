# StormGuardAI architecture

## Current request and alert flow

```mermaid
flowchart TD
  User[Citizen or response-team user] --> PWA[Responsive Flask templates and PWA shell]
  PWA --> Auth[Flask-Login authentication]
  PWA --> API[Flask blueprints and JSON API]
  API --> GPS[Browser GPS, user-consented]
  API --> Weather[OpenWeather service, configured key required]
  Weather --> DB[(SQLAlchemy database)]
  Weather --> ML[Saved Random Forest artifact]
  ML --> Risk[Risk score and recommendation]
  Risk --> DB
  Team[Authorized admin/disaster team] --> API
  API --> Incident[DisasterIncident]
  Incident --> Targeting[Fresh location checks, Haversine, 50/100 km caps]
  Targeting --> Delivery[DisasterAlertDelivery records]
  Delivery --> DB
  Delivery -. provider integrations are not connected .-> Notify[Future SMS or push providers]
  DB --> PWA
```

## Application components

- `run.py` creates the Flask app through `app.create_app()`.
- `app/__init__.py` configures Flask, SQLAlchemy, Flask-Login, JWT extension support, and blueprints. `db.create_all()` creates missing tables without deleting existing tables.
- `app/models.py` defines account, weather, prediction, alert, report, shelter, sensor, SOS, incident, and delivery entities.
- `app/auth`, `app/dashboard`, `app/maps`, `app/reports`, `app/alerts`, and `app/main` provide web routes. `app/api` provides authenticated mobile/session endpoints and status.
- `app/services/weather_service.py` fetches provider weather. GPS is obtained in the browser and validated/stored by the API. The other provider-named service classes are unimplemented interfaces.
- `app/ml/model.py` loads the checked-in classifier and exposes a prediction result. Its training helper can explicitly train from a supplied dataset or synthetic fallback; loading a missing/broken artifact does not silently train.
- `app/static/manifest.json` and `app/static/service-worker.js` provide PWA metadata and a cache for the landing page and static shell. Backend-dependent and authenticated tasks require a network connection.

## Data and security boundaries

User coordinates are optional and include source and update time. Incident targeting ignores stale locations older than 24 hours, rejects invalid coordinates, writes one row per incident/user (unique constraint), and does not target beyond 100 km. Nearby users are within 50 km. The current delivery service creates records only; it does not send notifications. Only `admin` and `disaster_team` roles may create incident records. New public registrations receive the `user` role.

The application defaults to SQLite in Flask's instance folder unless `DATABASE_URL` selects another database. `db.create_all()` is not a schema migration system. Use a backup and a proper migration before changing existing production schemas.

## Future deployment shape

```mermaid
flowchart LR
  Android[Android trusted web app or WebView] --> HTTPS[Managed HTTPS domain]
  Browser[Mobile and desktop browsers] --> HTTPS
  HTTPS --> Flask[Flask application]
  Flask --> PostgreSQL[(Managed PostgreSQL)]
  Flask --> Queue[Optional background worker and queue]
  Queue --> SMS[SMS gateway]
  Queue --> Push[Firebase or web push]
  Flask --> Providers[Verified weather, sensor, and disaster feeds]
  Flask --> ML[Versioned and evaluated model service]
```

These are extension points, not current integrations. Production deployment should add database migrations, secret management, rate limits, audit/retention policy for location data, monitoring, and reliable provider delivery before public use.
