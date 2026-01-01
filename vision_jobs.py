"""
Vision job management for background processing.

Tracks image processing jobs with status, progress, and results.
Uses in-memory storage (could be upgraded to Redis/SQLite for persistence).
"""

import json
import threading
import uuid
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, date
from pathlib import Path
from typing import Dict, List, Optional, Any
import csv
import io

from image_processor import (
    extract_exif,
    parse_filename_date,
    prepare_for_vision,
    copy_to_storage,
    is_supported_image
)
from llm.vision import vision
from llm.client import ollama
from llm.prompts.vision import (
    VISION_ANALYZER,
    vision_enrichment_prompt,
    batch_synthesis_prompt
)


@dataclass
class ImageResult:
    """Result of processing a single image."""
    filename: str
    original_path: str
    stored_path: str
    timestamp_actual: str
    timestamp_confidence: str
    description: str
    tags: str
    layers: str
    toxicity: int
    nutrient_density: int
    decay_state: str
    synthesis: str
    people_count: int = 0
    error: Optional[str] = None


@dataclass
class VisionJob:
    """A vision processing job."""
    id: str
    status: str  # pending, processing, complete, error
    total_images: int
    processed: int = 0
    current_image: Optional[str] = None
    results: List[ImageResult] = field(default_factory=list)
    errors: List[Dict] = field(default_factory=list)
    batch_synthesis: Optional[Dict] = None
    created_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None


# In-memory job store
_jobs: Dict[str, VisionJob] = {}
_lock = threading.Lock()


def create_job(image_count: int) -> str:
    """Create a new vision processing job."""
    job_id = str(uuid.uuid4())[:8]
    job = VisionJob(
        id=job_id,
        status="pending",
        total_images=image_count
    )
    with _lock:
        _jobs[job_id] = job
    return job_id


def get_job(job_id: str) -> Optional[VisionJob]:
    """Get a job by ID."""
    return _jobs.get(job_id)


def list_jobs() -> List[Dict]:
    """List all jobs with summary info."""
    return [
        {
            "id": job.id,
            "status": job.status,
            "total_images": job.total_images,
            "processed": job.processed,
            "created_at": job.created_at.isoformat(),
            "completed_at": job.completed_at.isoformat() if job.completed_at else None,
            "has_synthesis": job.batch_synthesis is not None
        }
        for job in _jobs.values()
    ]


def update_job_status(job_id: str, status: str):
    """Update job status."""
    job = get_job(job_id)
    if job:
        job.status = status
        if status == "complete":
            job.completed_at = datetime.now()


def update_job_progress(job_id: str, current_image: str):
    """Update current image being processed."""
    job = get_job(job_id)
    if job:
        job.current_image = current_image


def add_job_result(job_id: str, result: ImageResult):
    """Add a result to the job."""
    job = get_job(job_id)
    if job:
        job.results.append(result)
        job.processed = len(job.results) + len(job.errors)


def add_job_error(job_id: str, filename: str, error: str):
    """Add an error to the job."""
    job = get_job(job_id)
    if job:
        job.errors.append({"filename": filename, "error": error})
        job.processed = len(job.results) + len(job.errors)


def set_batch_synthesis(job_id: str, synthesis: Dict):
    """Set the batch synthesis report."""
    job = get_job(job_id)
    if job:
        job.batch_synthesis = synthesis


def process_single_image(image_path: Path, job_id: str) -> Optional[ImageResult]:
    """
    Process a single image through the vision pipeline.

    1. Extract EXIF metadata
    2. Parse filename for date fallback
    3. Copy to storage
    4. Prepare for vision model
    5. Run vision analysis
    6. Run enrichment
    7. Return structured result
    """
    filename = image_path.name
    update_job_progress(job_id, filename)

    try:
        # Extract metadata
        exif = extract_exif(image_path)
        timestamp = exif.get("timestamp")
        confidence = "exact" if timestamp else "fuzzy"

        # Fallback to filename parsing
        if not timestamp:
            parsed_date, parsed_conf = parse_filename_date(filename)
            if parsed_date:
                timestamp = parsed_date
                confidence = parsed_conf

        # Default to today if no timestamp found
        if not timestamp:
            timestamp = datetime.now()
            confidence = "fuzzy"

        # Copy to storage
        stored_path = copy_to_storage(image_path)

        # Prepare for vision
        image_b64 = prepare_for_vision(image_path)

        # Run vision analysis
        description = vision.analyze_image(
            image_base64=image_b64,
            prompt="Describe what you see in this photograph. Note the setting, objects, number of people, atmosphere, and any notable details.",
            system=VISION_ANALYZER,
            temperature=0.3,
            max_tokens=800
        )

        # Count people mentioned in description
        people_count = _estimate_people_count(description)

        # Build location string if available
        location = None
        if exif.get("latitude") and exif.get("longitude"):
            location = f"{exif['latitude']:.4f}, {exif['longitude']:.4f}"

        # Run enrichment with text model
        enrichment_prompt = vision_enrichment_prompt(
            description=description,
            timestamp=timestamp.strftime("%Y-%m-%d") if timestamp else None,
            location=location
        )

        enrichment_response = ollama.chat(
            prompt=enrichment_prompt,
            max_tokens=600,
            temperature=0.4,
            json_mode=True
        )

        # Parse enrichment
        try:
            enrichment = json.loads(enrichment_response)
        except json.JSONDecodeError:
            # Fallback defaults
            enrichment = {
                "tags": ["photo", "memory", "archive", "visual", "moment"],
                "layers": "self",
                "toxicity": 1,
                "nutrient_density": 3,
                "decay_state": "fresh",
                "synthesis": description[:200]
            }

        # Build result
        result = ImageResult(
            filename=filename,
            original_path=str(image_path),
            stored_path=str(stored_path),
            timestamp_actual=timestamp.strftime("%Y-%m-%d") if timestamp else "",
            timestamp_confidence=confidence,
            description=description,
            tags=",".join(enrichment.get("tags", []))[:200],
            layers=enrichment.get("layers", "self"),
            toxicity=min(5, max(0, int(enrichment.get("toxicity", 1)))),
            nutrient_density=min(5, max(0, int(enrichment.get("nutrient_density", 3)))),
            decay_state=enrichment.get("decay_state", "fresh"),
            synthesis=enrichment.get("synthesis", "")[:500],
            people_count=people_count
        )

        add_job_result(job_id, result)
        return result

    except Exception as e:
        add_job_error(job_id, filename, str(e))
        return None


def _estimate_people_count(description: str) -> int:
    """Estimate number of people from description text."""
    desc_lower = description.lower()

    # Check for explicit numbers
    number_words = {
        "no people": 0, "empty": 0, "alone": 1, "one person": 1,
        "two people": 2, "couple": 2, "pair": 2,
        "three people": 3, "four people": 4, "five people": 5,
        "group": 4, "crowd": 10, "many people": 8,
        "several people": 4, "few people": 3
    }

    for phrase, count in number_words.items():
        if phrase in desc_lower:
            return count

    # Check for person/people mentions
    if "person" in desc_lower or "someone" in desc_lower:
        return 1
    if "people" in desc_lower:
        return 3  # Default for "people" without number

    return 0


def run_batch_synthesis(job_id: str) -> Optional[Dict]:
    """
    Run batch synthesis on a completed job.

    Analyzes patterns across all processed images.
    """
    job = get_job(job_id)
    if not job or job.status != "complete" or not job.results:
        return None

    # Collect synthesis paragraphs
    summaries = [r.synthesis for r in job.results if r.synthesis]

    # Calculate date range
    dates = [r.timestamp_actual for r in job.results if r.timestamp_actual]
    date_range = None
    if dates:
        sorted_dates = sorted(dates)
        date_range = f"{sorted_dates[0]} to {sorted_dates[-1]}"

    # Calculate tag frequency
    all_tags = []
    for r in job.results:
        all_tags.extend(r.tags.split(","))
    tag_frequency = dict(Counter(t.strip() for t in all_tags if t.strip()))

    # Calculate solo ratio
    solo_count = sum(1 for r in job.results if r.people_count <= 1)
    solo_ratio = solo_count / len(job.results) if job.results else 0.5

    # Generate batch synthesis prompt
    prompt = batch_synthesis_prompt(
        summaries=summaries[:20],  # Limit to avoid context overflow
        date_range=date_range,
        tag_frequency=tag_frequency,
        solo_ratio=solo_ratio
    )

    try:
        response = ollama.chat(
            prompt=prompt,
            max_tokens=1500,
            temperature=0.5,
            json_mode=True
        )

        synthesis = json.loads(response)
        synthesis["generated_at"] = datetime.now().isoformat()
        synthesis["image_count"] = len(job.results)
        synthesis["date_range"] = date_range
        synthesis["tag_frequency"] = tag_frequency
        synthesis["solo_ratio"] = solo_ratio

        set_batch_synthesis(job_id, synthesis)
        return synthesis

    except Exception as e:
        return {"error": str(e)}


def export_job_csv(job_id: str) -> Optional[str]:
    """
    Export job results as CSV ready for memory matter import.

    Returns CSV string matching memory_matter.csv schema.
    """
    job = get_job(job_id)
    if not job or not job.results:
        return None

    output = io.StringIO()
    writer = csv.writer(output)

    # Header matching memory_matter.csv
    headers = [
        "id", "timestamp_actual", "timestamp_confidence", "source_type",
        "source_date", "raw", "layers", "tags", "toxicity",
        "nutrient_density", "decay_state", "pool_reaction", "linked_matter"
    ]
    writer.writerow(headers)

    today = date.today().isoformat()

    for i, result in enumerate(job.results):
        # Combine description and synthesis for raw field
        raw_content = f"{result.description}\n\n---\n\n{result.synthesis}"

        writer.writerow([
            "",  # id - will be assigned on import
            result.timestamp_actual,
            result.timestamp_confidence,
            "artifact",  # source_type for images
            today,
            raw_content,
            result.layers,
            result.tags,
            result.toxicity,
            result.nutrient_density,
            result.decay_state,
            result.stored_path,  # pool_reaction stores image path
            ""  # linked_matter
        ])

    return output.getvalue()


def get_job_status(job_id: str) -> Optional[Dict]:
    """Get detailed job status for API response."""
    job = get_job(job_id)
    if not job:
        return None

    return {
        "id": job.id,
        "status": job.status,
        "total_images": job.total_images,
        "processed": job.processed,
        "current_image": job.current_image,
        "results": [
            {
                "filename": r.filename,
                "timestamp_actual": r.timestamp_actual,
                "timestamp_confidence": r.timestamp_confidence,
                "description": r.description[:300] + "..." if len(r.description) > 300 else r.description,
                "tags": r.tags,
                "layers": r.layers,
                "toxicity": r.toxicity,
                "nutrient_density": r.nutrient_density,
                "decay_state": r.decay_state,
                "synthesis": r.synthesis,
                "stored_path": r.stored_path,
                "people_count": r.people_count
            }
            for r in job.results
        ],
        "errors": job.errors,
        "batch_synthesis": job.batch_synthesis,
        "created_at": job.created_at.isoformat(),
        "completed_at": job.completed_at.isoformat() if job.completed_at else None
    }
