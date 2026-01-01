"""
Spotify integration API routes.

Handles OAuth flow, data extraction, and processing pipeline.
"""

import sys
import asyncio
from pathlib import Path
from datetime import date
from typing import Optional
from fastapi import APIRouter, HTTPException, BackgroundTasks, Query
from fastapi.responses import RedirectResponse
from pydantic import BaseModel

# Add parent for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from spotify.auth import SpotifyAuth
from spotify.processor import SpotifyProcessor
from spotify.models import DailyAnalysis, TemporalSynthesisReport

router = APIRouter()


# In-memory processing state
# In production, this would be per-session or use a proper task queue
processing_state = {
    "active": False,
    "stage": None,
    "progress": 0.0,
    "current_day": None,
    "results": [],
    "error": None,
    "synthesis": None,
    "json_data": None  # Temp storage for JSON upload
}


class ProcessRequest(BaseModel):
    """Request to start API-based processing."""
    start_date: Optional[date] = None
    end_date: Optional[date] = None


class JsonUploadRequest(BaseModel):
    """Request to process uploaded JSON data."""
    data: list[dict]
    start_date: Optional[date] = None
    end_date: Optional[date] = None


class CredentialsRequest(BaseModel):
    """Request to set Spotify credentials."""
    client_id: str
    client_secret: str


@router.get("/status")
async def get_status():
    """
    Check Spotify connection and processing status.

    Returns:
        connected: Whether we have valid Spotify tokens
        configured: Whether client credentials are set
        processing: Whether a processing job is running
    """
    auth = SpotifyAuth()
    return {
        "connected": auth.is_connected(),
        "configured": auth.is_configured(),
        "processing": processing_state["active"]
    }


@router.post("/credentials")
async def set_credentials(request: CredentialsRequest):
    """
    Set Spotify API credentials.

    These are stored in config/spotify.json.
    """
    auth = SpotifyAuth()
    auth.config["client_id"] = request.client_id
    auth.config["client_secret"] = request.client_secret
    auth._save_config()

    return {"success": True, "message": "Credentials saved"}


@router.get("/auth/url")
async def get_auth_url():
    """
    Get Spotify OAuth authorization URL.

    Returns:
        url: The authorization URL to redirect the user to
    """
    auth = SpotifyAuth()

    try:
        url = auth.get_auth_url()
        return {"url": url}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/callback")
async def oauth_callback(code: str = Query(...), error: Optional[str] = Query(None)):
    """
    Handle OAuth callback from Spotify.

    Exchanges the authorization code for tokens and redirects to frontend.
    """
    if error:
        # Redirect to frontend with error
        return RedirectResponse(url=f"http://localhost:5173/spotify?error={error}")

    auth = SpotifyAuth()

    try:
        auth.exchange_code(code)
        # Redirect to frontend on success
        return RedirectResponse(url="http://localhost:5173/spotify?success=true")
    except Exception as e:
        return RedirectResponse(url=f"http://localhost:5173/spotify?error={str(e)}")


@router.post("/disconnect")
async def disconnect():
    """
    Disconnect Spotify account by clearing stored tokens.
    """
    auth = SpotifyAuth()
    auth.disconnect()
    return {"success": True}


@router.post("/process")
async def start_processing(
    request: ProcessRequest,
    background_tasks: BackgroundTasks
):
    """
    Start processing Spotify history from API.

    Runs as a background task. Poll /progress for updates.
    """
    if processing_state["active"]:
        raise HTTPException(status_code=409, detail="Processing already in progress")

    auth = SpotifyAuth()
    if not auth.is_connected():
        raise HTTPException(status_code=401, detail="Not connected to Spotify")

    # Reset state
    processing_state["active"] = True
    processing_state["error"] = None
    processing_state["results"] = []
    processing_state["synthesis"] = None
    processing_state["stage"] = "starting"
    processing_state["progress"] = 0.0

    background_tasks.add_task(
        run_api_processing,
        request.start_date,
        request.end_date
    )

    return {"started": True}


@router.post("/process/json")
async def process_json_upload(
    request: JsonUploadRequest,
    background_tasks: BackgroundTasks
):
    """
    Process uploaded Extended History JSON.

    Runs as a background task. Poll /progress for updates.
    """
    if processing_state["active"]:
        raise HTTPException(status_code=409, detail="Processing already in progress")

    if not request.data:
        raise HTTPException(status_code=400, detail="No data provided")

    # Reset state
    processing_state["active"] = True
    processing_state["error"] = None
    processing_state["results"] = []
    processing_state["synthesis"] = None
    processing_state["stage"] = "starting"
    processing_state["progress"] = 0.0
    processing_state["json_data"] = request.data

    background_tasks.add_task(
        run_json_processing,
        request.data,
        request.start_date,
        request.end_date
    )

    return {"started": True}


@router.get("/progress")
async def get_progress():
    """
    Get current processing progress.

    Returns:
        active: Whether processing is running
        stage: Current stage (fetching, aggregating, analyzing, synthesizing)
        progress: 0-1 progress value
        current_day: The day currently being analyzed
        results_count: Number of days analyzed so far
        error: Error message if failed
    """
    return {
        "active": processing_state["active"],
        "stage": processing_state["stage"],
        "progress": processing_state["progress"],
        "current_day": processing_state["current_day"],
        "results_count": len(processing_state["results"]),
        "error": processing_state["error"]
    }


@router.get("/results")
async def get_results():
    """
    Get processing results.

    Returns:
        daily_analyses: List of analyzed days
        synthesis: Temporal synthesis report (if complete)
    """
    return {
        "daily_analyses": [r.model_dump() for r in processing_state["results"]],
        "synthesis": processing_state["synthesis"].model_dump() if processing_state["synthesis"] else None
    }


@router.post("/cancel")
async def cancel_processing():
    """
    Cancel current processing job.
    """
    if processing_state["active"]:
        processing_state["active"] = False
        processing_state["error"] = "Cancelled by user"
        return {"cancelled": True}
    return {"cancelled": False, "message": "No processing in progress"}


# Background task functions

def run_api_processing(start_date: Optional[date], end_date: Optional[date]):
    """Background task for API-based processing."""
    processor = SpotifyProcessor()

    try:
        analyses = []

        for update in processor.process_api_history(start_date, end_date):
            if not processing_state["active"]:
                # Cancelled
                break

            processing_state["stage"] = update.stage
            processing_state["progress"] = update.progress
            processing_state["current_day"] = update.current_day

            if update.result:
                processing_state["results"].append(update.result)
                analyses.append(update.result)

            if update.error:
                processing_state["error"] = update.error
                processing_state["active"] = False
                return

        if processing_state["active"] and analyses:
            # Generate temporal synthesis
            processing_state["stage"] = "synthesizing"
            processing_state["progress"] = 0.95

            synthesis = processor.generate_temporal_synthesis(analyses)
            processing_state["synthesis"] = synthesis
            processing_state["progress"] = 1.0

    except Exception as e:
        processing_state["error"] = str(e)
    finally:
        processing_state["active"] = False
        processing_state["json_data"] = None


def run_json_processing(
    data: list[dict],
    start_date: Optional[date],
    end_date: Optional[date]
):
    """Background task for JSON processing."""
    processor = SpotifyProcessor()

    try:
        analyses = []

        for update in processor.process_json_history(data, start_date, end_date):
            if not processing_state["active"]:
                # Cancelled
                break

            processing_state["stage"] = update.stage
            processing_state["progress"] = update.progress
            processing_state["current_day"] = update.current_day

            if update.result:
                processing_state["results"].append(update.result)
                analyses.append(update.result)

            if update.error:
                processing_state["error"] = update.error
                processing_state["active"] = False
                return

        if processing_state["active"] and analyses:
            # Generate temporal synthesis
            processing_state["stage"] = "synthesizing"
            processing_state["progress"] = 0.95

            synthesis = processor.generate_temporal_synthesis(analyses)
            processing_state["synthesis"] = synthesis
            processing_state["progress"] = 1.0

    except Exception as e:
        processing_state["error"] = str(e)
    finally:
        processing_state["active"] = False
        processing_state["json_data"] = None
