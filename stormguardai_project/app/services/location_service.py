"""
StormGuardAI Location Services

Handles browser-provided GPS coordinates and
location-related helper functions.

IMPORTANT:
The application does NOT use a hardcoded location.
The browser provides the user's actual coordinates.
"""


def validate_coordinates(latitude, longitude):
    """
    Validate latitude and longitude values.

    Returns:
        tuple: (latitude, longitude)

    Raises:
        ValueError: If coordinates are invalid.
    """

    latitude = float(latitude)
    longitude = float(longitude)

    if not -90 <= latitude <= 90:
        raise ValueError("Invalid latitude.")

    if not -180 <= longitude <= 180:
        raise ValueError("Invalid longitude.")

    return latitude, longitude


def build_location(latitude, longitude, accuracy=None):
    """
    Create a standardized location dictionary.

    The coordinates come from the user's browser.
    """

    latitude, longitude = validate_coordinates(
        latitude,
        longitude
    )

    return {
        "lat": latitude,
        "lon": longitude,
        "accuracy": accuracy,
        "source": "browser_geolocation",
    }


def get_nearby_shelters_placeholder(lat, lon):
    """
    Temporary shelter helper.

    NOTE:
    This function should NOT create fake shelters for the
    production system.

    It is kept temporarily for compatibility with existing
    project code.

    Later, shelters should come from the database or a
    verified external source.
    """

    return []