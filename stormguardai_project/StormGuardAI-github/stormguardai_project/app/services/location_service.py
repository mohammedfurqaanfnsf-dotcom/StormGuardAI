def get_browser_location_placeholder():
    return {
        "lat": 17.3850,
        "lon": 78.4867,
        "source": "browser geolocation placeholder",
    }

def get_nearby_shelters_placeholder(lat, lon):
    return [
        {"name": "City Shelter A", "address": "Main Road, City Center", "lat": lat + 0.01, "lon": lon + 0.01},
        {"name": "City Shelter B", "address": "North Zone Community Hall", "lat": lat - 0.02, "lon": lon + 0.015},
    ]
