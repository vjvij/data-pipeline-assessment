# Customer Data Pipeline

A dockerized data pipeline with three services:
- **Flask Mock Server** (port 5000) — serves customer data from a JSON file
- **FastAPI Pipeline Service** (port 8000) — ingests Flask data into PostgreSQL
- **PostgreSQL** (port 5432) — stores customer records

## Architecture

```
Flask API (5000) → FastAPI Ingest (8000) → PostgreSQL (5432)
```

## Prerequisites

- Docker Desktop (running)
- Python 3.10+
- Git

## Project Structure

```
project-root/
├── docker-compose.yml
├── README.md
├── mock-server/
│   ├── app.py
│   ├── data/customers.json
│   ├── Dockerfile
│   └── requirements.txt
└── pipeline-service/
    ├── main.py
    ├── models/
    │   └── customer.py
    ├── services/
    │   └── ingestion.py
    ├── database.py
    ├── Dockerfile
    └── requirements.txt
```

## Quick Start

### 1. Start all services
```bash
docker-compose up -d --build
```

Wait ~15 seconds for all services to be healthy, then test:

### 2. Test Flask Mock Server
```bash
# Health check
curl http://localhost:5000/api/health

# Get paginated customers
curl "http://localhost:5000/api/customers?page=1&limit=5"

# Get single customer
curl http://localhost:5000/api/customers/CUST001

# Test 404
curl http://localhost:5000/api/customers/INVALID
```

### 3. Ingest data into PostgreSQL
```bash
curl -X POST http://localhost:8000/api/ingest
# Expected: {"status": "success", "records_processed": 20}
```

### 4. Query from PostgreSQL via FastAPI
```bash
# Paginated list
curl "http://localhost:8000/api/customers?page=1&limit=5"

# Single customer
curl http://localhost:8000/api/customers/CUST001

# Test 404
curl http://localhost:8000/api/customers/INVALID
```

### 5. Stop services
```bash
docker-compose down
# To also remove volumes (clears DB):
docker-compose down -v
```

## API Reference

### Flask Mock Server (port 5000)

| Endpoint | Method | Description |
|---|---|---|
| `/api/health` | GET | Health check |
| `/api/customers` | GET | Paginated list (`?page=1&limit=10`) |
| `/api/customers/{id}` | GET | Single customer or 404 |

### FastAPI Pipeline Service (port 8000)

| Endpoint | Method | Description |
|---|---|---|
| `/api/health` | GET | Health check |
| `/api/ingest` | POST | Fetch all from Flask → upsert to PostgreSQL |
| `/api/customers` | GET | Paginated list from DB (`?page=1&limit=10`) |
| `/api/customers/{id}` | GET | Single customer from DB or 404 |
| `/docs` | GET | Auto-generated Swagger UI |

## Environment Variables (pipeline-service)

| Variable | Default | Description |
|---|---|---|
| `DATABASE_URL` | `postgresql://postgres:password@postgres:5432/customer_db` | PostgreSQL connection string |
| `FLASK_BASE_URL` | `http://mock-server:5000` | Flask service URL |
