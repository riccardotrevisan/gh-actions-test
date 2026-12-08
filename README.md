# gh-actions-test
Repository used to test GitHub Actions.

It contains a small FastAPI microservice with simulated sensor temperatures.

## Setup
With [uv](https://docs.astral.sh/uv/). This creates `.venv` and installs the app and development dependencies listed in `pyproject.toml`:

```bash
uv sync
```

## Run

```bash
uv run uvicorn app.main:app --reload
```

Interactive docs: <http://127.0.0.1:8000/docs> (or <http://127.0.0.1:8000/redoc>).

## Endpoints

Current temperature (`sensor_number * 2.5`):

```bash
curl http://127.0.0.1:8000/sensors/4/temperature
```

Forecast from form data (`sensor_number * 2.5 - hours_ahead`):

```bash
curl -X POST http://127.0.0.1:8000/forecast/form -F sensor_number=4 -F hours_ahead=3
```

Forecast from a JSON payload:

```bash
curl -X POST http://127.0.0.1:8000/forecast/json -H 'Content-Type: application/json' -d '{"sensor_number": 4, "hours_ahead": 3}'
```

## Test

```bash
uv run pytest -v
```
