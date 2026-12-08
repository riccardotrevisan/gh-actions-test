"""FastAPI microservice returning (simulated) sensor temperatures and forecasts."""

from typing import Annotated

from fastapi import FastAPI, Form, Path
from pydantic import BaseModel, Field

TEMPERATURE_FACTOR = 2.5

SENSOR_DESCRIPTION = "Sensor number (0 or greater)."
HOURS_DESCRIPTION = "How many hours ahead to forecast (0 or greater)."

app = FastAPI(
    title="Sensor Temperature API",
    description=(
        "A small service for learning GitHub Actions.\n\n"
        "Temperatures are simulated:\n\n"
        f"* current temperature = `sensor_number * {TEMPERATURE_FACTOR}`\n"
        f"* forecast = `sensor_number * {TEMPERATURE_FACTOR} - hours_ahead`"
    ),
    version="0.1.0",
    openapi_tags=[
        {"name": "sensors", "description": "Current sensor readings."},
        {"name": "forecast", "description": "Temperature forecasts."},
    ],
)


class TemperatureReading(BaseModel):
    """Current temperature of a sensor."""

    sensor_number: int = Field(description=SENSOR_DESCRIPTION, examples=[4])
    temperature: float = Field(description="Current temperature.", examples=[10.0])


class ForecastRequest(BaseModel):
    """Input for a temperature forecast."""

    sensor_number: int = Field(ge=0, description=SENSOR_DESCRIPTION, examples=[4])
    hours_ahead: int = Field(ge=0, description=HOURS_DESCRIPTION, examples=[3])


class ForecastResponse(BaseModel):
    """Forecast temperature of a sensor."""

    sensor_number: int = Field(description=SENSOR_DESCRIPTION, examples=[4])
    hours_ahead: int = Field(description=HOURS_DESCRIPTION, examples=[3])
    temperature: float = Field(description="Forecast temperature.", examples=[7.0])


def build_forecast(sensor_number: int, hours_ahead: int) -> ForecastResponse:
    """Compute the forecast shared by the form and JSON endpoints."""
    return ForecastResponse(
        sensor_number=sensor_number,
        hours_ahead=hours_ahead,
        temperature=sensor_number * TEMPERATURE_FACTOR - hours_ahead,
    )


@app.get(
    "/sensors/{sensor_number}/temperature",
    tags=["sensors"],
    summary="Get a sensor's temperature",
    response_description="The current temperature of the sensor.",
)
def get_temperature(
    sensor_number: Annotated[int, Path(ge=0, description=SENSOR_DESCRIPTION, examples=[4])],
) -> TemperatureReading:
    """Return the current temperature of one sensor.

    The temperature is the sensor number multiplied by a fixed factor.
    """
    return TemperatureReading(
        sensor_number=sensor_number,
        temperature=sensor_number * TEMPERATURE_FACTOR,
    )


@app.post(
    "/forecast/form",
    tags=["forecast"],
    summary="Forecast a temperature (form data)",
    response_description="The forecast temperature.",
)
def forecast_from_form(
    sensor_number: Annotated[int, Form(ge=0, description=SENSOR_DESCRIPTION, examples=[4])],
    hours_ahead: Annotated[int, Form(ge=0, description=HOURS_DESCRIPTION, examples=[3])],
) -> ForecastResponse:
    """Forecast a sensor's temperature from **form data** fields.

    The forecast is the sensor number multiplied by a fixed factor,
    minus the hours ahead.
    """
    return build_forecast(sensor_number, hours_ahead)


@app.post(
    "/forecast/json",
    tags=["forecast"],
    summary="Forecast a temperature (JSON)",
    response_description="The forecast temperature.",
)
def forecast_from_json(request: ForecastRequest) -> ForecastResponse:
    """Forecast a sensor's temperature from a **JSON** payload.

    The forecast is the sensor number multiplied by a fixed factor,
    minus the hours ahead.
    """
    return build_forecast(request.sensor_number, request.hours_ahead)
