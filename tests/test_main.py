"""Tests for all endpoints, using FastAPI's TestClient."""

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

FORECAST_CASES = [(4, 3, 7.0), (0, 0, 0.0), (3, 0, 7.5), (1, 10, -7.5)]

INVALID_FORECASTS = [
    {},
    {"sensor_number": 4},
    {"hours_ahead": 3},
    {"sensor_number": "abc", "hours_ahead": 3},
    {"sensor_number": 4, "hours_ahead": 1.5},
    {"sensor_number": -1, "hours_ahead": 3},
    {"sensor_number": 4, "hours_ahead": -1},
]


@pytest.mark.parametrize("sensor, expected", [(0, 0.0), (1, 2.5), (4, 10.0)])
def test_get_temperature(sensor, expected):
    response = client.get(f"/sensors/{sensor}/temperature")

    assert response.status_code == 200
    assert response.json() == {"sensor_number": sensor, "temperature": expected}


@pytest.mark.parametrize("sensor", ["abc", "1.5", "-1"])
def test_get_temperature_invalid(sensor):
    response = client.get(f"/sensors/{sensor}/temperature")

    assert response.status_code == 422


def test_get_temperature_missing_sensor():
    # Without a sensor number the URL matches no route.
    assert client.get("/sensors/temperature").status_code == 404


@pytest.mark.parametrize("sensor, hours, expected", FORECAST_CASES)
@pytest.mark.parametrize("path, body", [("/forecast/form", "data"), ("/forecast/json", "json")])
def test_forecast(path, body, sensor, hours, expected):
    payload = {"sensor_number": sensor, "hours_ahead": hours}

    response = client.post(path, **{body: payload})  # type: ignore

    assert response.status_code == 200
    assert response.json() == {**payload, "temperature": expected}


@pytest.mark.parametrize("payload", INVALID_FORECASTS)
@pytest.mark.parametrize("path, body", [("/forecast/form", "data"), ("/forecast/json", "json")])
def test_forecast_invalid(path, body, payload):
    response = client.post(path, **{body: payload})

    assert response.status_code == 422


@pytest.mark.parametrize("path, body", [("/forecast/form", "json"), ("/forecast/json", "data")])
def test_forecast_wrong_content_type(path, body):
    response = client.post(path, **{body: {"sensor_number": 4, "hours_ahead": 3}})  # type: ignore

    assert response.status_code == 422


def test_openapi_lists_all_endpoints():
    paths = client.get("/openapi.json").json()["paths"]

    assert set(paths) == {
        "/sensors/{sensor_number}/temperature",
        "/forecast/form",
        "/forecast/json",
    }


@pytest.mark.parametrize("path", ["/docs", "/redoc"])
def test_docs_pages(path):
    assert client.get(path).status_code == 200
