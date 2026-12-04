"""Tests unitaires du module api (aucun appel réseau réel)."""

import logging
from unittest.mock import Mock

import pytest
import requests
from click.testing import CliRunner

from meteocli import api, cli
from meteocli.models import Place
from meteocli.weather_codes import describe_code


def fake_get(payload):
    response = Mock(status_code=200)
    response.json.return_value = payload
    return Mock(return_value=response)


def test_geocode_returns_place(monkeypatch):
    payload = {
        "results": [{"name": "Lyon", "country": "France", "latitude": 45.7, "longitude": 4.8}]
    }
    monkeypatch.setattr(api.requests, "get", fake_get(payload))
    assert api.geocode("Lyon") == Place("Lyon", "France", 45.7, 4.8)


def test_geocode_unknown_city_logs_warning(monkeypatch, caplog):
    monkeypatch.setattr(api.requests, "get", fake_get({}))
    with pytest.raises(api.WeatherError, match="introuvable"):
        api.geocode("xxx")
    assert any(r.levelno == logging.WARNING for r in caplog.records)


def test_network_error_becomes_weather_error(monkeypatch, caplog):
    monkeypatch.setattr(
        api.requests, "get", Mock(side_effect=requests.ConnectionError("hors ligne"))
    )
    with pytest.raises(api.WeatherError, match="Erreur réseau"):
        api.geocode("Lyon")
    assert any(r.levelno == logging.ERROR for r in caplog.records)


def test_fetch_forecast_sends_days_and_timeout(monkeypatch):
    get = fake_get({})
    monkeypatch.setattr(api.requests, "get", get)
    api.fetch_forecast(45.7, 4.8, 5)
    assert get.call_args.kwargs["params"]["forecast_days"] == 5
    assert get.call_args.kwargs["timeout"] == api.TIMEOUT


def test_invalid_api_response_logs_critical(monkeypatch, caplog):
    monkeypatch.setattr(cli, "setup_logging", lambda verbose: None)
    monkeypatch.setattr(cli, "geocode", lambda city: Place("Lyon", "France", 45.7, 4.8))
    monkeypatch.setattr(cli, "fetch_forecast", lambda lat, lon, days: {})
    result = CliRunner().invoke(cli.main, ["Lyon"])
    assert result.exit_code == 1
    assert any(r.levelno == logging.CRITICAL for r in caplog.records)


def test_unknown_weather_code_logs_warning(caplog):
    assert describe_code(12345) == "Inconnu"
    assert "12345" in caplog.text
