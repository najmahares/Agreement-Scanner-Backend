from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware
from sqlalchemy import inspect, text

from app.core.database import Base, engine
from app.models import User, Scan, Clause, RevokedToken
from app.ml.model import model
from app.routers.auth import limiter
from app.routers.auth import router as auth_router
from app.routers.scans import router as scans_router

Base.metadata.create_all(bind=engine)

# --- Automatic migrations for existing databases ---
def run_migrations():
    inspector = inspect(engine)

    # Add columns to users table
    user_columns = [col['name'] for col in inspector.get_columns('users')]
    if 'is_verified' not in user_columns:
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE users ADD COLUMN is_verified BOOLEAN DEFAULT FALSE NOT NULL"))
    if 'verification_token' not in user_columns:
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE users ADD COLUMN verification_token VARCHAR(255)"))
    if 'failed_login_attempts' not in user_columns:
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE users ADD COLUMN failed_login_attempts INTEGER DEFAULT 0 NOT NULL"))
    if 'locked_until' not in user_columns:
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE users ADD COLUMN locked_until TIMESTAMPTZ"))

    # Add columns to scans table
    scan_columns = [col['name'] for col in inspector.get_columns('scans')]
    if 'risk_score' not in scan_columns:
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE scans ADD COLUMN risk_score INTEGER DEFAULT 0 NOT NULL"))

run_migrations()

app = FastAPI(
    title="Agreement Risk Scanner API",
    description="Backend API for analyzing contractual clauses.",
    version="1.0.0",
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["*"],
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(scans_router)

@app.get("/")
def root():
    return {"message": "Agreement Risk Scanner API. Visit /docs for documentation."}

@app.get("/health")
def health_check():
    return {"status": "ok", "model_loaded": model is not None}