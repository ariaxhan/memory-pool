"""
FastAPI backend for Synthesis Pool.
Serves data from CSV files to the Svelte frontend.

Background worker runs autonomous bacteria operations:
- Auto-discovery of synthesis clusters
- Auto-synthesis of top-ranked opportunities
- Auto-oracle analysis on new memories
- Auto-person extraction during synthesis
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sys
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("api")

# Add parent directory to path to import existing modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from api.routes import matter, synthesis, pool, export, bacteria, predict, insights, chat, settings, vision, spotify, ingest, oracle, embeddings, config, sparks, preflights, players, engagement
from api.background import start_background_worker, stop_background_worker, get_worker_status


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage background worker lifecycle."""
    logger.info("Starting Synthesis Pool API with autonomous bacteria...")
    await start_background_worker()
    yield
    logger.info("Shutting down background worker...")
    await stop_background_worker()


app = FastAPI(
    title="Synthesis Pool API",
    description="API for the personal data archaeology system with autonomous bacteria",
    version="0.2.0",
    lifespan=lifespan
)

# CORS for local development (multiple frontend ports)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
        "http://localhost:5175",
        "http://127.0.0.1:5175",
        "http://localhost:5176",
        "http://127.0.0.1:5176",
    ],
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
app.include_router(insights.router, prefix="/api/insights", tags=["insights"])
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])
app.include_router(settings.router, prefix="/api/settings", tags=["settings"])
app.include_router(vision.router, prefix="/api/vision", tags=["vision"])
app.include_router(spotify.router, prefix="/api/spotify", tags=["spotify"])
app.include_router(ingest.router, prefix="/api/ingest", tags=["ingest"])
app.include_router(oracle.router, prefix="/api/oracle", tags=["oracle"])
app.include_router(embeddings.router, prefix="/api/embeddings", tags=["embeddings"])
app.include_router(config.router, prefix="/api/config", tags=["config"])

# Intelligence API (CollabVault AgentDB)
app.include_router(sparks.router, prefix="/api/sparks", tags=["intelligence"])
app.include_router(preflights.router, prefix="/api/preflights", tags=["intelligence"])
app.include_router(players.router, prefix="/api/players", tags=["intelligence"])
app.include_router(engagement.router, prefix="/api/engagement", tags=["intelligence"])


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "alive", "pool": "breathing"}


@app.get("/api/worker/status")
async def worker_status():
    """Get autonomous background worker status."""
    return get_worker_status()


@app.post("/api/worker/trigger")
async def trigger_worker():
    """Manually trigger a bacteria cycle (for testing)."""
    from api.background import worker
    import asyncio

    # Run a cycle immediately
    if worker.running:
        asyncio.create_task(worker._run_bacteria_cycle())
        return {"status": "triggered", "message": "Bacteria cycle started"}
    else:
        return {"status": "error", "message": "Worker not running"}
