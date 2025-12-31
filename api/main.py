"""
FastAPI backend for Synthesis Pool.
Serves data from CSV files to the Svelte frontend.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sys
from pathlib import Path

# Add parent directory to path to import existing modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from api.routes import matter, synthesis, pool, export, bacteria, predict

app = FastAPI(
    title="Synthesis Pool API",
    description="API for the personal data archaeology system",
    version="0.1.0"
)

# CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(matter.router, prefix="/api/matter", tags=["matter"])
app.include_router(synthesis.router, prefix="/api/synthesis", tags=["synthesis"])
app.include_router(pool.router, prefix="/api/pool", tags=["pool"])
app.include_router(export.router, prefix="/api/export", tags=["export"])
app.include_router(bacteria.router, prefix="/api", tags=["bacteria"])
app.include_router(predict.router, prefix="/api/predict", tags=["predict"])


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "alive", "pool": "breathing"}
