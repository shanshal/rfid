# AGENTS.md

## Scope
This guide is for agentic coding assistants operating in:
`/home/shanshal/Projects/College/backend`

The repository contains three parts:
- FastAPI backend (`app/`)
- React frontend (`rfid-tracker-frontend/`)
- Arduino firmware (`arduino_codes/`)

## Instruction Sources
Checked for extra rules files:
- `.cursorrules`: not found
- `.cursor/rules/`: not found
- `.github/copilot-instructions.md`: not found

If these files are added later, treat them as authoritative and update this document.

## Repository Map
- `app/main.py`: FastAPI app factory and middleware
- `app/api/v1/endpoints/`: API route handlers
- `app/services/`: business/service logic
- `app/schemas/`: Pydantic request/response models
- `app/db/`: data storage abstractions (currently fake in-memory user table)
- `app/utils/publisher.py`: MQTT publisher helper
- `app/utils/subscriber.py`: MQTT subscriber helper
- `rfid-tracker-frontend/src/services/api.js`: frontend API client
- `arduino_codes/esp32_rfid_publisher/esp32_rfid_publisher.ino`: ESP32 RFID publisher
- `docker-compose.yml`: local multi-service runtime

## Setup Commands

### Backend setup
From repo root:
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Frontend setup
```bash
cd rfid-tracker-frontend
npm install
```

## Build / Run / Lint / Test

### Backend run
Dev:
```bash
uvicorn app.main:app --reload
```

Standard:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Backend lint/format
No Python linter/formatter is configured in repository files yet.
No `ruff`, `black`, `flake8`, `pyproject.toml`, or `setup.cfg` detected.

### Backend tests
No test suite currently exists (`tests/` not found).

When adding tests, standardize on `pytest` and use:
```bash
pytest
pytest tests/test_file.py
pytest tests/test_file.py::test_case_name
pytest -k "keyword"
```

Single-test execution (`::test_case_name`) is preferred for fast iteration.

### Frontend run/lint/build
From `rfid-tracker-frontend/`:
```bash
npm run dev
npm run lint
npm run build
npm run preview
```

### Frontend tests
No frontend test runner is configured at the moment.

If adding tests, prefer a runner that supports single-test execution.
Example target shape:
```bash
npx vitest src/pages/Scan.test.jsx -t "renders rows"
```

### Docker compose
From repo root:
```bash
docker compose up --build
docker compose down
```

Services started:
- Backend: `http://localhost:8000`
- Frontend: `http://localhost:5173`

## API Contract Notes
Backend routes are versioned under `/api/v1`.

Current app endpoints include:
- `/health`
- `/users`
- `/scans`
- `/instruments`
- `/alerts`

Frontend should call backend using `VITE_API_URL`, defaulting to:
`http://localhost:8000/api/v1`

Tracking routes (`/scans`, `/instruments`, `/alerts`) are backed by live MQTT ingestion.
They may return empty arrays until events arrive on MQTT topics.

Expected MQTT payloads:
- Scan topic (`rfid/scan`): `{"device_id":"esp32-01","rfid_uid":"2ED02C1F"}`
- Status topic (`rfid/status`): `{"device_id":"esp32-01","status":"alive"}`

## Python Style Conventions
- Follow PEP 8.
- Use type hints for function signatures.
- Keep route handlers thin; move data/business logic into `app/services/`.
- Prefer explicit imports; avoid wildcard imports.
- Import order: stdlib, third-party, local (`app.*`).
- Use `snake_case` for variables/functions/modules.
- Use `PascalCase` for classes.
- Use `UPPER_SNAKE_CASE` for constants.
- Use dataclasses or schemas where already established.

## React/JS Style Conventions
- Keep components functional (hooks-based), matching current codebase.
- Component filenames and component names: `PascalCase`.
- Variables/functions: `camelCase`.
- Prefer one default export per component file as currently used.
- Keep async API calls wrapped in `try/catch`.
- Render loading, error, and empty states for API-backed views.
- Respect ESLint rules in `rfid-tracker-frontend/eslint.config.js`.

## Error Handling Guidelines
- Backend: raise domain errors in services; map to HTTP errors in endpoints.
- Frontend: never assume API fields always exist; provide fallbacks.
- Log actionable error context, but avoid leaking secrets.
- Do not swallow exceptions silently.

## Security and Secrets
- Never commit `.env` files or credentials.
- `arduino_codes/...ino` currently contains WiFi credentials; treat as sensitive and rotate if shared.
- Keep MQTT and API credentials in env vars when possible.

## Architecture and Change Discipline
- Preserve existing folder boundaries (`api` vs `services` vs `schemas`).
- Keep diffs focused; avoid unrelated refactors.
- Update docs when changing commands, ports, or route contracts.
- Backward compatibility: prefer additive API changes where possible.

## Definition of Done for Agent Changes
- Code compiles/runs for touched subproject.
- Lint passes where configured.
- Tests pass where present, or new tests added for behavior changes.
- Docs updated (`AGENTS.md`, README, or relevant file) if workflows changed.
- No secrets introduced in commit.

## Quick Verification Checklist
- Backend health responds: `GET /api/v1/health`
- Frontend loads without CORS errors.
- Frontend pages calling API show loading/error-safe behavior.
- Docker compose starts both containers cleanly.
- MQTT test publish updates `GET /api/v1/scans`.
