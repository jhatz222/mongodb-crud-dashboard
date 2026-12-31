# Animal Shelter CRUD Dashboard

[![Python tests](https://github.com/jhatz222/mongodb-crud-dashboard/actions/workflows/tests.yml/badge.svg)](https://github.com/jhatz222/mongodb-crud-dashboard/actions/workflows/tests.yml)

A Python and MongoDB portfolio project based on James (JJ) Hatzibiros's 2024 database coursework. The original submission included a Jupyter Dash notebook that read a local CSV and a separate Python CRUD module for MongoDB. This December 2026 portfolio edition uses those concepts in a standalone Dash application, with AI-assisted refactoring and additional tests.

## Features

- Filter and sort shelter records by animal type and table fields.
- View a breed-distribution chart that reflects the filtered records.
- Select a record to display its location, with coordinate validation.
- Use a reusable MongoDB CRUD class for creating, reading, updating, and deleting documents.
- Run with included **synthetic demonstration data** or read a configured MongoDB collection.

## Quick start (no database required)

Requires Python 3.11 or 3.12.

```sh
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:8050. The bundled CSV contains 12 fictional records; the map tiles require internet access. The original coursework dataset and logo are not included.

## Optional MongoDB mode

Start a local MongoDB instance, then set `MONGODB_URI` to the connection string using your terminal environment (for example, `mongodb://localhost:27017`). Optional variables `MONGODB_DATABASE` and `MONGODB_COLLECTION` default to `animal_shelter` and `outcomes`.

```sh
python seed.py
python app.py
```

The seed script upserts only the demonstration records by their synthetic IDs. Do not point it at an unrelated or production database. The dashboard reads the collection; write operations are exposed by the CRUD module, not by the dashboard UI.

## Test the project

```sh
python -m unittest discover -s tests -v
```

**Verified:** All 17 unit tests passed locally and in GitHub Actions; dependency installation and a Dash startup smoke test also passed ([CI run](https://github.com/jhatz222/mongodb-crud-dashboard/actions/runs/52941707294)). The unit suite checks filtering, empty records, coordinate boundaries, selection, and all four CRUD operations. MongoDB calls are mocked: a running database is not needed for these tests. The CI workflow repeats those checks on pushes and pull requests.

## Structure

| File | Purpose |
| --- | --- |
| [app.py](app.py) | Dashboard layout and callbacks |
| [crud.py](crud.py) | MongoDB data access |
| [dashboard_data.py](dashboard_data.py) | CSV loading, filtering and coordinate validation |
| [seed.py](seed.py) | Optional demo database seeding |
| [tests/](tests/) | Automated tests |
| [data/sample_outcomes.csv](data/sample_outcomes.csv) | Fictional local sample data |

## Portfolio review

The 2026 review replaces the original notebook-specific execution and machine-specific paths with a standalone app; adds environment-based database configuration, a synthetic demo dataset, unit tests, and clearer error handling; and keeps database connection configuration out of the source. The original academic submission is preserved separately.

This is a learning project. The dashboard is a read-only demo; the mock tests do not establish integration with a live MongoDB database or production readiness.
