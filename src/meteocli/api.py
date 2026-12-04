"""Appels HTTP vers l'API Open-Meteo (gratuite, sans clé)."""

import logging

import requests

from meteocli.models import Place

logger = logging.getLogger(__name__)

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
TIMEOUT = 10


class WeatherError(Exception):
    """Erreur fonctionnelle (ville introuvable, réseau, ...)."""


def _get_json(url: str, params: dict) -> dict:
    """Envoie un GET et renvoie le JSON ; lève WeatherError si la requête échoue."""
    logger.debug("Requête GET %s avec %s", url, params)
    try:
        response = requests.get(url, params=params, timeout=TIMEOUT)
        response.raise_for_status()
        data = response.json()
    except requests.RequestException as exc:
        logger.error("Échec de la requête vers %s : %s", url, exc)
        raise WeatherError(f"Erreur réseau : {exc}") from exc
    logger.debug("Réponse HTTP %s reçue de %s", response.status_code, url)
    return data


def geocode(city: str) -> Place:
    """Renvoie le lieu correspondant à city ; lève WeatherError s'il est introuvable."""
    data = _get_json(GEOCODING_URL, {"name": city, "count": 1, "language": "fr"})
    results = data.get("results")
    if not results:
        logger.warning("Aucun résultat de géocodage pour %r", city)
        raise WeatherError(f"Ville introuvable : {city}")
    r = results[0]
    place = Place(r["name"], r.get("country", ""), r["latitude"], r["longitude"])
    logger.info("Ville trouvée : %s (%s, %s)", place.name, place.latitude, place.longitude)
    return place


def fetch_forecast(latitude: float, longitude: float, days: int) -> dict:
    """Renvoie le JSON brut des prévisions sur days jours pour ces coordonnées."""
    logger.info("Récupération des prévisions sur %d jour(s)", days)
    return _get_json(
        FORECAST_URL,
        {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,wind_speed_10m,weather_code",
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,weather_code",
            "timezone": "auto",
            "forecast_days": days,
        },
    )
