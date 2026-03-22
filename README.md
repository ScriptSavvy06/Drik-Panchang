# Panchang Backend API

A delivery-ready Panchang API backend built with FastAPI and `pyswisseph` for precise astronomical calculations. It provides high-accuracy data similar to DrikPanchang without relying on static approximations.

## Prerequisites
- Python 3.11+
- PostgreSQL
- Redis (Optional, for caching if enabled)
- Ephemeris files (`.se1` files) from the Swiss Ephemeris. You'll need at least `sepl_18.se1` and `semo_18.se1` (or whichever ones cover the required dates). Place them inside the `ephe/` folder.

## Setup Instructions

1. **Clone and Install**
```bash
python -m venv venv
source venv/bin/activate  # Or `venv\Scripts\activate` on Windows
pip install -r requirements.txt
```

2. **Configuration**
Copy `.env.example` to `.env` and fill in your DB/Redis credentials.

3. **Database Setup**
```bash
alembic upgrade head # If using alembic for migrations (stubbed out)
```

4. **Running the API**
```bash
uvicorn app.main:app --reload
```

Or using Docker:
```bash
docker-compose up -d
```

## API Documentation
Once running, interactive API docs are available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
