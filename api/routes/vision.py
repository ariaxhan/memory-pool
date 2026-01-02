"""
Vision routes - image processing and analysis endpoints.

Handles image upload, processing, status polling, and export.
"""

import shutil
import tempfile
import threading
from pathlib import Path
from typing import List, Dict

from fastapi import APIRouter, HTTPException, UploadFile, File, BackgroundTasks
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from datetime import date
import io
import sys

# Add parent directories for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from image_processor import (
    is_supported_image,
    ensure_images_dir,
    get_processing_info,
    SUPPORTED_EXTENSIONS
)
from vision_jobs import (
    create_job,
    get_job,
    get_job_status,
    list_jobs,
    update_job_status,
    process_single_image,
    run_batch_synthesis,
    export_job_csv
)
from llm.vision import vision
from operations import feed_memory
from models import TimestampConfidence, DecayState


class VisionSaveRequest(BaseModel):
    """Request to save vision results as memory matter."""
    job_id: str

router = APIRouter()


def process_images_background(job_id: str, temp_paths: List[Path]):
    """
    Background task to process images sequentially.

    Args:
        job_id: The job ID to update
        temp_paths: List of paths to temporary image files
    """
    update_job_status(job_id, "processing")

    for image_path in temp_paths:
        try:
            if is_supported_image(image_path):
                process_single_image(image_path, job_id)
        except Exception as e:
            # Error already logged in process_single_image
            pass
        finally:
            # Clean up temp file
            try:
                image_path.unlink()
            except Exception:
                pass

    update_job_status(job_id, "complete")


@router.post("/process")
async def process_images(
    files: List[UploadFile] = File(...),
    background_tasks: BackgroundTasks = None
) -> Dict:
    """
    Upload and process images.

    Accepts multiple image files, saves them temporarily,
    and starts background processing.

    Returns job_id for status polling.
    """
    if not files:
        raise HTTPException(status_code=400, detail="No files provided")

    # Filter to supported image types
    valid_files = []
    for file in files:
        ext = Path(file.filename).suffix.lower()
        if ext in SUPPORTED_EXTENSIONS:
            valid_files.append(file)

    if not valid_files:
        raise HTTPException(
            status_code=400,
            detail=f"No supported image files found. Supported types: {', '.join(SUPPORTED_EXTENSIONS)}"
        )

    # Create temp directory for this batch
    temp_dir = Path(tempfile.mkdtemp(prefix="vision_"))
    temp_paths = []

    try:
        # Save files to temp location
        for file in valid_files:
            temp_path = temp_dir / file.filename
            with open(temp_path, "wb") as f:
                content = await file.read()
                f.write(content)
            temp_paths.append(temp_path)

        # Create job
        job_id = create_job(len(temp_paths))

        # Start background processing in a thread
        thread = threading.Thread(
            target=process_images_background,
            args=(job_id, temp_paths)
        )
        thread.daemon = True
        thread.start()

        return {
            "job_id": job_id,
            "total_images": len(temp_paths),
            "status": "pending",
            "message": f"Processing {len(temp_paths)} images"
        }

    except Exception as e:
        # Clean up on error
        shutil.rmtree(temp_dir, ignore_errors=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status/{job_id}")
async def get_processing_status(job_id: str) -> Dict:
    """
    Get the status of a processing job.

    Returns progress, results so far, and any errors.
    """
    status = get_job_status(job_id)
    if not status:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")

    return status


@router.get("/jobs")
async def get_all_jobs() -> Dict:
    """
    List all vision processing jobs.
    """
    jobs = list_jobs()
    return {
        "count": len(jobs),
        "jobs": jobs
    }


@router.post("/synthesize/{job_id}")
async def synthesize_batch(job_id: str) -> Dict:
    """
    Run batch synthesis on a completed job.

    Analyzes patterns across all processed images and
    generates a comprehensive synthesis report.
    """
    job = get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")

    if job.status != "complete":
        raise HTTPException(
            status_code=400,
            detail=f"Job must be complete before synthesis. Current status: {job.status}"
        )

    if not job.results:
        raise HTTPException(
            status_code=400,
            detail="No results to synthesize"
        )

    # Run synthesis
    synthesis = run_batch_synthesis(job_id)

    if not synthesis:
        raise HTTPException(status_code=500, detail="Synthesis generation failed")

    if "error" in synthesis:
        raise HTTPException(status_code=500, detail=synthesis["error"])

    return {
        "success": True,
        "job_id": job_id,
        "synthesis": synthesis
    }


@router.get("/export/{job_id}")
async def export_results_csv(job_id: str):
    """
    Export job results as CSV ready for memory matter import.

    Returns a downloadable CSV file.
    """
    job = get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")

    csv_content = export_job_csv(job_id)
    if not csv_content:
        raise HTTPException(status_code=400, detail="No results to export")

    output = io.BytesIO(csv_content.encode('utf-8'))

    return StreamingResponse(
        output,
        media_type="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename=vision_export_{job_id}.csv"
        }
    )


@router.get("/capabilities")
async def get_capabilities() -> Dict:
    """
    Get information about vision processing capabilities.

    Returns supported formats, model availability, etc.
    """
    info = get_processing_info()
    vision_available = vision.is_available()

    return {
        "vision_model_available": vision_available,
        "vision_model": vision.model,
        **info,
        "ready": vision_available and info["pil_available"]
    }


@router.delete("/jobs/{job_id}")
async def delete_job(job_id: str) -> Dict:
    """
    Delete a job and its results.

    Note: Does not delete stored images.
    """
    job = get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")

    # For now, just mark as deleted by clearing results
    # In a real implementation, we'd remove from _jobs dict
    job.results = []
    job.batch_synthesis = None
    job.status = "deleted"

    return {
        "success": True,
        "message": f"Job {job_id} deleted"
    }


@router.post("/save/{job_id}")
async def save_to_pool(job_id: str) -> Dict:
    """
    Save vision job results directly as memory matter.

    Converts each processed image into a memory entry
    and saves to the pool.
    """
    job = get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")

    if job.status != "complete":
        raise HTTPException(
            status_code=400,
            detail=f"Job must be complete before saving. Current status: {job.status}"
        )

    if not job.results:
        raise HTTPException(
            status_code=400,
            detail="No results to save"
        )

    saved_ids = []
    errors = []

    for i, result in enumerate(job.results):
        try:
            # Parse timestamp confidence
            confidence_str = result.get("timestamp_confidence", "exact")
            try:
                confidence = TimestampConfidence(confidence_str)
            except ValueError:
                confidence = TimestampConfidence.EXACT

            # Parse decay state
            decay_str = result.get("decay_state", "fresh")
            try:
                decay = DecayState(decay_str)
            except ValueError:
                decay = DecayState.FRESH

            # Parse date
            timestamp_str = result.get("timestamp_actual", "")
            try:
                timestamp = date.fromisoformat(timestamp_str)
            except ValueError:
                timestamp = date.today()

            # Build the raw content - description is the main content
            description = result.get("description", "")
            synthesis = result.get("synthesis", "")
            filename = result.get("filename", "")
            stored_path = result.get("stored_path", "")

            # Combine description and synthesis for richer memory
            raw_parts = []
            if description:
                raw_parts.append(description)
            if synthesis:
                raw_parts.append(f"\n\nVisual synthesis: {synthesis}")

            raw = "\n".join(raw_parts) if raw_parts else f"Image: {filename}"

            # Clamp values
            toxicity = min(5, max(0, int(result.get("toxicity", 1))))
            nutrient = min(5, max(0, int(result.get("nutrient_density", 3))))

            # Get layers - default to self|environmental for images
            layers = result.get("layers", "self|environmental")
            if not layers:
                layers = "self|environmental"

            # Get tags
            tags = result.get("tags", "")

            # Feed to pool
            memory = feed_memory(
                timestamp_actual=timestamp,
                timestamp_confidence=confidence,
                source_type="image",
                raw=raw,
                layers=layers,
                tags=tags,
                toxicity=toxicity,
                nutrient_density=nutrient,
                decay_state=decay,
                pool_reaction=None,
                linked_matter=stored_path if stored_path else None
            )

            saved_ids.append(memory.id)
        except Exception as e:
            errors.append({"index": i, "filename": result.get("filename", "unknown"), "error": str(e)})

    return {
        "success": len(errors) == 0,
        "saved_count": len(saved_ids),
        "saved_ids": saved_ids,
        "errors": errors,
        "job_id": job_id
    }
