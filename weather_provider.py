import os
import requests


BASE_URL = "https://api.open-meteo.com/v1/forecast"


def fetch_forecast(latitude, longitude):
    response = requests.get(
        BASE_URL,
        params={
            "latitude": latitude,
            "longitude": longitude,
            "hourly": "temperature_2m,relative_humidity_2m,wind_speed_10m,precipitation_probability",
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max",
            "timezone": "UTC",
        },
        timeout=float(os.getenv("PROVIDER_TIMEOUT_SECONDS", "20")),
    )
    response.raise_for_status()
    return response.json()
