# Ops Incident API

A minimal backend + infrastructure project for tracking operational incidents.

## Tech Stack
- Python
- FastAPI
- SQLite
- Docker
- Pytest
- GitHub Actions

## Features
- Create and list incidents
- Resolve incidents
- Calculate MTTR (Mean Time To Resolve)
- Persist data in SQLite
- Containerized with Docker
- CI pipeline with GitHub Actions
- Basic validation to test robustness against bad input

## Project Structure
```
ops-incident-api/
├── app/
│   ├── db.py
│   ├── main.py
│   └── schemas.py
├── tests/
│   └── test_api.py
├── .github/workflows/ci.yml
├── Dockerfile
├── requirements.txt
├── .gitignore
└── README.md
```

## Run Locally
```bash
python -m venv .venv
source .venv/bin/activate   # Linux/macOS
# .venv\Scripts\activate    # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open:
- API: http://127.0.0.1:8000
- Swagger docs: http://127.0.0.1:8000/docs

## Run Tests
```bash
pytest
```

## Run with Docker
```bash
docker build -t ops-incident-api .
docker run -p 8000:8000 ops-incident-api
```

## Example Requests
Create incident:
```bash
curl -X POST http://127.0.0.1:8000/incidents \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Database connection spike",
    "description": "Service started timing out",
    "severity": "high"
  }'
```

Resolve incident:
```bash
curl -X PATCH http://127.0.0.1:8000/incidents/1/resolve
```

Get MTTR:
```bash
curl http://127.0.0.1:8000/metrics/mttr
```

## GitHub Push
```bash
git init
git add .
git commit -m "Initial commit: Ops Incident API"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/ops-incident-api.git
git push -u origin main
```
