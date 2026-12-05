"""OpenWeather client with input and response validation."""

import math
import os

import requests


OPENWEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"


def fetch_current_weather(lat: float, lon: float):
    """Return real weather observations or a safe, user-readable error."""
    try:
        lat, lon = float(lat), float(lon)
    except (TypeError, ValueError) as exc:
        raise ValueError("Valid latitude and longitude are required.") from exc

    if (not math.isfinite(lat) or not math.isfinite(lon)
            or not -90 <= lat <= 90 or not -180 <= lon <= 180):
        raise ValueError("Coordinates are outside valid ranges.")

    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Live weather is not configured. Set OPENWEATHER_API_KEY to enable it."
        )

    try:
        response = requests.get(
            OPENWEATHER_URL,
            params={"lat": lat, "lon": lon, "appid": api_key, "units": "metric"},
            timeout=10,
        )
        response.raise_for_status()
        data = response.json()
        main = data["main"]
        rain = data.get("rain") or {}
        weather = {
            "temperature": float(main["temp"]),
            "humidity": float(main["humidity"]),
            "rainfall": float(rain.get("1h", rain.get("3h", 0.0))),
            "wind_speed": float(data["wind"]["speed"]),
            "pressure": float(main["pressure"]),
            "condition": str(data["weather"][0]["main"]),
        }
    except requests.RequestException as exc:
        raise RuntimeError(
            "Unable to fetch live weather. Check the connection and try again."
        ) from exc
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        raise RuntimeError(
            "The weather provider returned incomplete or invalid data."
        ) from exc

    numeric_fields = ("temperature", "humidity", "rainfall", "wind_speed", "pressure")
    if not all(math.isfinite(weather[field]) for field in numeric_fields):
        raise RuntimeError("The weather provider returned invalid measurements.")
    return weather
