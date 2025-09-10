# src/services/geolocation.py
import requests
from src.config import GOOGLE_API_KEY

def get_nearest_atc_language(lat: float, lon: float) -> str:
    """
    Determines the primary language of the nearest ATC based on geolocation.
    In a real-world scenario, this would query a database of ATC locations and their languages.
    For this example, we'll return a hardcoded language.
    """
    # Placeholder logic
    print(f"Fetching language for location: LAT={lat}, LON={lon}")
    # Example: Assume if in a certain lat/lon box, it's Spanish. Otherwise, English.
    if 25.0 < lat < 49.0 and -125.0 < lon < -66.0:
        return "en-US" # United States
    elif 36.0 < lat < 43.0 and -9.0 < lon < 3.0:
         return "es-ES" # Spain
    else:
        return "en-US"