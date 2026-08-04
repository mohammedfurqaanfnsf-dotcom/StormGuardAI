import os
import requests

OPENWEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"

def fetch_current_weather(lat: float, lon: float):
    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        return {
            "temperature": 29.0,
            "humidity": 76,
            "rainfall": 14.5,
            "wind_speed": 8.2,
            "pressure": 1006,
            "condition": "Simulated Weather (API key missing)",
        }

    params = {
        "lat": lat,
        "lon": lon,
        "appid": api_key,
        "units": "metric",
    }
    response = requests.get(OPENWEATHER_URL, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()
    rain = 0.0
    if "rain" in data and "1h" in data["rain"]:
        rain = float(data["rain"]["1h"])
    elif "rain" in data and "3h" in data["rain"]:
        rain = float(data["rain"]["3h"])

    return {
        "temperature": float(data["main"]["temp"]),
        "humidity": float(data["main"]["humidity"]),
        "rainfall": rain,
        "wind_speed": float(data["wind"]["speed"]),
        "pressure": float(data["main"]["pressure"]),
        "condition": str(data["weather"][0]["main"]),
    }
