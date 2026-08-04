# StormGuardAI

AI-powered hyperlocal weather prediction and disaster early warning system.

## Features
- Login and registration
- MySQL database schema
- OpenWeather API integration
- Random Forest flood risk prediction
- User dashboard and admin dashboard
- Shelter map with Leaflet/OpenStreetMap
- Emergency alerts
- Disaster report submission
- Charts and prediction history
- Future-ready placeholders for IoT, GPS, offline maps, cell tower location, satellite data, SMS, Firebase, drone image detection

## Folder Structure
- `app/` Flask application
- `app/ml/` machine learning module
- `app/services/` API and business logic
- `app/templates/` HTML pages
- `database/` SQL schema
- `docs/` documentation assets

## Setup
1. Create a virtual environment.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and fill values.
4. Create the MySQL database:
   ```sql
   SOURCE database/schema.sql;
   ```
5. Run the app:
   ```bash
   python run.py
   ```

## Important Notes
- If `OPENWEATHER_API_KEY` is missing, the app uses simulated weather values so the project still runs.
- The ML model uses a synthetic dataset initially. Replace it with real historical weather/disaster data for better accuracy.
- The advanced future modules are scaffolded as interfaces/placeholders and can be extended later.

## Database Tables
- users
- weather_data
- predictions
- alerts
- shelters
- user_reports
- emergency_contacts
- alert_history
- api_logs

## System Architecture
```mermaid
flowchart LR
  UI[Frontend HTML/CSS/JS] --> Flask[Flask Backend]
  Flask --> Weather[OpenWeather API]
  Flask --> DB[(MySQL)]
  Flask --> ML[Random Forest Model]
  Flask --> Maps[Leaflet / Google Maps]
  ML --> Alerts[Emergency Alert Engine]
  Alerts --> DB
```

## ER Diagram
```mermaid
erDiagram
  USERS ||--o{ WEATHER_DATA : fetches
  USERS ||--o{ PREDICTIONS : creates
  USERS ||--o{ ALERTS : receives
  USERS ||--o{ USER_REPORTS : submits
  WEATHER_DATA ||--o{ PREDICTIONS : used_for
  PREDICTIONS ||--o{ ALERTS : triggers
```

## Use Case Diagram
```mermaid
flowchart TB
  User((User)) --> Login[Login/Register]
  User --> ViewWeather[View Weather]
  User --> Predict[View Prediction]
  User --> Alerts[View Alerts]
  User --> Report[Report Disaster]
  User --> Map[View Shelter Map]
  Admin((Admin)) --> Dashboard[Admin Dashboard]
  Admin --> Stats[Charts and Statistics]
```

## DFD Level 0
```mermaid
flowchart LR
  User --> System[StormGuardAI System]
  Admin --> System
  WeatherAPI --> System
  System --> MySQL[(MySQL Database)]
  System --> Maps[Maps & Shelter Display]
  System --> Alerts[Emergency Alerts]
```

## DFD Level 1
```mermaid
flowchart LR
  User --> Auth[Authentication]
  Auth --> DB[(MySQL)]
  User --> Weather[Weather Fetch]
  Weather --> DB
  Weather --> ML[Prediction Engine]
  ML --> DB
  ML --> Alerts[Alert Generator]
  User --> Reports[Disaster Reporting]
  Reports --> DB
  User --> Maps[Evacuation Map]
```

## Module Diagram
```mermaid
flowchart TB
  Frontend --> AuthModule
  Frontend --> DashboardModule
  Frontend --> MapsModule
  Backend --> WeatherModule
  Backend --> MLModule
  Backend --> AlertModule
  Backend --> ReportModule
  Backend --> DatabaseModule
```

## Future Ready Interfaces
- IoT sensors connector
- GPS service
- Offline map cache
- Cell tower geolocation
- Satellite data parser
- SMS alert gateway
- Firebase notification adapter
- Drone image detection pipeline
