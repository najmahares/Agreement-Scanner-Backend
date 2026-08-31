# Agreement Scanner Backend

FastAPI backend for the Agreement Risk Scanner. Detects and explains potentially risky contractual clauses using a pre-trained machine learning model.

## Features

- Secure user registration and authentication using JWT & Argon2
- Rate limiting, account lockout, and anti-enumeration security
- Refresh token support
- URL scraping for Terms of Service documents (via `requests` & `beautifulsoup4`)
- ML-based clause extraction and risk classification
- Risk Score out of 100 calculated from weighted priorities
- PostgreSQL database support

## Tech Stack

- Python 3.10+
- FastAPI
- SQLAlchemy
- PostgreSQL
- Pydantic
- scikit-learn (Model)
- slowapi (Rate Limiting)

## Local Development

1. Create a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   Install dependencies:
   ```

bash
pip install -r requirements.txt
Create your .env file (see .env.example):

env
DATABASE_URL= url
ACCESS_TOKEN_EXPIRE_MINUTES= time
REFRESH_TOKEN_EXPIRE_MINUTES=time
CORS_ORIGINS=http://localhost:3000
JWT_PRIVATE_KEY=
JWT_PUBLIC_KEY=
Start the server:

bash
uvicorn main:app --reload
Deployment (Render)
Root Directory: .

Build Command:

bash
pip install -r requirements.txt
Start Command:

bash
uvicorn main:app --host 0.0.0.0 --port $PORT
Environment Variables: Add all variables from your .env file to Render's Environment tab.

API Endpoints
POST /api/v1/auth/register

POST /api/v1/auth/login

POST /api/v1/auth/refresh

GET /api/v1/auth/me

POST /api/v1/auth/logout

POST /api/v1/scans

POST /api/v1/scans/from-url

GET /api/v1/scans

GET /api/v1/scans/{scan_id}

DELETE /api/v1/scans/{scan_id}

Disclaimer
This project is intended for research, educational, and decision-support purposes. It does not provide legal advice.
