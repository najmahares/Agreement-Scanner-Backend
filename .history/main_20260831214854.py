from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app.core.database import Base, engine
from app.models import User, Scan, Clause, RevokedToken
from app.ml.model import model
from app.routers.auth import limiter
from app.routers.auth import router as auth_router
from app.routers.scans import router as scans_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Agreement Risk Scanner API",
    description="Backend API for analyzing contractual clauses.",
    version="1.0.0",
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)

# Change this line: Allow Render's domain
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["localhost", "127.0.0.1", "agreement-scanner-backend.onrender.com", ".onrender.com"],
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://your-frontend.vercel.app"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(scans_router)

# Add a root route to prevent 400 on the main URL
@app.get("/")
def root():
    return {
        "message": "Agreement Risk Scanner API is running! Visit /docs for documentation."
    }

@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "model_loaded": model is not None,
    }