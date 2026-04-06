# College RFID Tracker

Monorepo for a college biomedical RFID tracking project:
- FastAPI backend (`app/`)
- React frontend (`rfid-tracker-frontend/`)
- ESP32 RFID publisher (`arduino_codes/`)

## Run Locally Without Docker

### Backend
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Backend URL: `http://localhost:8000`

### Frontend
```bash
cd rfid-tracker-frontend
npm install
npm run dev
```

Frontend URL: `http://localhost:5173`

## Run With Docker Compose
From repo root:

```bash
docker compose up --build
```

Services:
- Backend: `http://localhost:8000`
- Frontend: `http://localhost:5173`

Stop services:

```bash
docker compose down
```

## API Notes
API is versioned under `/api/v1` and includes:
- `/health`
- `/users`
- `/scans`
- `/instruments`
- `/alerts`

Frontend uses `VITE_API_URL` (defaults to `http://localhost:8000/api/v1`).

Tracking endpoints are now fed by MQTT events (`rfid/scan` and `rfid/status`).
When no MQTT scans have been received yet, `/scans`, `/instruments`, and `/alerts` return empty arrays.

## Environment Variables
Use `.env.example` as reference.

Important variables:
- `API_V1_PREFIX`
- `CORS_ORIGINS`
- `MQTT_ENABLED`
- `MQTT_HOST`, `MQTT_PORT`, `MQTT_TOPIC`
- `MQTT_TOPIC_SCAN`, `MQTT_TOPIC_STATUS`, `MQTT_CLIENT_ID`

### Publish a test scan
```bash
python app/utils/publisher.py "2E D0 2C 1F"
```

## Lint / Build

Frontend:
```bash
cd rfid-tracker-frontend
npm run lint
npm run build
```

Backend currently has no linter/test config committed.
