"""
Memory Matter routes - CRUD operations and querying.
"""
from fastapi import APIRouter, HTTPException, Query, BackgroundTasks
from pydantic import BaseModel
from typing import Optional, List
from datetime import date
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from operations import feed_memory, query_memory, ensure_data_files
from models import MemoryMatter, TimestampConfidence, DecayState
from data.profiles import check_and_update_profiles
import pandas as pd

router = APIRouter()

DATA_DIR = Path(__file__).parent.parent.parent / "data"


class MatterCreate(BaseModel):
    timestamp_actual: date
    timestamp_confidence: str = "exact"
    source_type: str = "journal"
    raw: str
    layers: str
    tags: str
    toxicity: int
    nutrient_density: int
    decay_state: str = "fresh"
    name: Optional[str] = None  # LLM-generated if not provided
    pool_reaction: Optional[str] = None
    linked_matter: Optional[str] = None


class MatterUpdate(BaseModel):
    timestamp_actual: Optional[date] = None
    timestamp_confidence: Optional[str] = None
    source_type: Optional[str] = None
    raw: Optional[str] = None
    layers: Optional[str] = None
    tags: Optional[str] = None
    toxicity: Optional[int] = None
    nutrient_density: Optional[int] = None
    decay_state: Optional[str] = None
    name: Optional[str] = None
    pool_reaction: Optional[str] = None
    linked_matter: Optional[str] = None


class MatterImport(BaseModel):
    rows: List[dict]


@router.get("")
async def list_matter(
    layer: Optional[str] = None,
    tag: Optional[str] = None,
    min_toxicity: Optional[int] = None,
    max_toxicity: Optional[int] = None,
    min_nutrient: Optional[int] = None,
    max_nutrient: Optional[int] = None,
    after: Optional[date] = None,
    before: Optional[date] = None,
    source: Optional[str] = None,
    decay: Optional[str] = None,
    search: Optional[str] = None,
    sort_by: Optional[str] = "timestamp_actual",
    sort_order: Optional[str] = "desc",
    limit: Optional[int] = None
):
    """List all memory matter with optional filtering."""
    ensure_data_files()

    csv_path = DATA_DIR / "memory_matter.csv"
    if not csv_path.exists():
        return []

    df = pd.read_csv(csv_path)
    if df.empty:
        return []

    # Apply filters
    if layer:
        df = df[df['layers'].str.contains(layer, case=False, na=False)]
    if tag:
        df = df[df['tags'].str.contains(tag, case=False, na=False)]
    if min_toxicity is not None:
        df = df[df['toxicity'] >= min_toxicity]
    if max_toxicity is not None:
        df = df[df['toxicity'] <= max_toxicity]
    if min_nutrient is not None:
        df = df[df['nutrient_density'] >= min_nutrient]
    if max_nutrient is not None:
        df = df[df['nutrient_density'] <= max_nutrient]
    if after:
        df = df[pd.to_datetime(df['timestamp_actual']) >= pd.Timestamp(after)]
    if before:
        df = df[pd.to_datetime(df['timestamp_actual']) <= pd.Timestamp(before)]
    if source:
        df = df[df['source_type'] == source]
    if decay:
        df = df[df['decay_state'] == decay]
    if search:
        df = df[df['raw'].str.contains(search, case=False, na=False)]

    # Sorting
    if sort_by in df.columns:
        ascending = sort_order != "desc"
        df = df.sort_values(by=sort_by, ascending=ascending)

    # Limit
    if limit:
        df = df.head(limit)

    # Convert to list of dicts, handling NaN values
    return df.fillna('').to_dict(orient='records')


@router.get("/{matter_id}")
async def get_matter(matter_id: str):
    """Get a single memory matter by ID."""
    ensure_data_files()

    csv_path = DATA_DIR / "memory_matter.csv"
    if not csv_path.exists():
        raise HTTPException(status_code=404, detail="Matter not found")

    df = pd.read_csv(csv_path)
    matter = df[df['id'] == matter_id]

    if matter.empty:
        raise HTTPException(status_code=404, detail="Matter not found")

    return matter.fillna('').to_dict(orient='records')[0]


@router.post("")
async def create_matter(matter: MatterCreate, background_tasks: BackgroundTasks):
    """Feed new memory matter to the pool."""
    try:
        result = feed_memory(
            timestamp_actual=matter.timestamp_actual,
            timestamp_confidence=matter.timestamp_confidence,
            source_type=matter.source_type,
            raw=matter.raw,
            layers=matter.layers,
            tags=matter.tags,
            toxicity=matter.toxicity,
            nutrient_density=matter.nutrient_density,
            decay_state=matter.decay_state,
            name=matter.name,
            pool_reaction=matter.pool_reaction,
            linked_matter=matter.linked_matter,
            auto_name=matter.name is None  # Auto-generate if not provided
        )
        # Trigger profile updates for mentioned people in background
        background_tasks.add_task(check_and_update_profiles, matter.raw)
        return result.to_dict()
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/import")
async def import_matter(data: MatterImport):
    """Bulk import memory matter from CSV data."""
    imported = []
    errors = []

    for i, row in enumerate(data.rows):
        try:
            # Parse dates - handle empty/null timestamps gracefully
            timestamp_actual = row.get('timestamp_actual')
            if isinstance(timestamp_actual, str):
                timestamp_actual = timestamp_actual.strip()
                if timestamp_actual:  # Only parse if not empty
                    timestamp_actual = date.fromisoformat(timestamp_actual)
                else:
                    timestamp_actual = None
            
            # Skip rows without timestamp_actual (required field)
            if timestamp_actual is None:
                errors.append({"row": i + 2, "error": "timestamp_actual is required and was invalid"})
                continue

            result = feed_memory(
                timestamp_actual=timestamp_actual,
                timestamp_confidence=row.get('timestamp_confidence', 'exact'),
                source_type=row.get('source_type', 'journal'),
                raw=row.get('raw', ''),
                layers=row.get('layers', ''),
                tags=row.get('tags', ''),
                toxicity=int(row.get('toxicity', 0)),
                nutrient_density=int(row.get('nutrient_density', 0)),
                decay_state=row.get('decay_state', 'fresh'),
                name=row.get('name'),
                pool_reaction=row.get('pool_reaction'),
                linked_matter=row.get('linked_matter'),
                auto_name=not row.get('name')  # Auto-generate if no name provided
            )
            imported.append(result.to_dict())
        except Exception as e:
            errors.append({"row": i + 2, "error": str(e)})

    return {"imported": len(imported), "errors": errors}


@router.put("/{matter_id}")
async def update_matter(matter_id: str, updates: MatterUpdate):
    """Update an existing memory matter."""
    ensure_data_files()

    csv_path = DATA_DIR / "memory_matter.csv"
    if not csv_path.exists():
        raise HTTPException(status_code=404, detail="Matter not found")

    df = pd.read_csv(csv_path)
    idx = df[df['id'] == matter_id].index

    if len(idx) == 0:
        raise HTTPException(status_code=404, detail="Matter not found")

    # Update fields
    update_data = updates.model_dump(exclude_none=True)
    for field, value in update_data.items():
        if isinstance(value, date):
            value = value.isoformat()
        df.loc[idx[0], field] = value

    # Save
    df.to_csv(csv_path, index=False)

    return df.loc[idx[0]].fillna('').to_dict()


@router.delete("/{matter_id}")
async def delete_matter(matter_id: str):
    """Delete a memory matter."""
    ensure_data_files()

    csv_path = DATA_DIR / "memory_matter.csv"
    if not csv_path.exists():
        raise HTTPException(status_code=404, detail="Matter not found")

    df = pd.read_csv(csv_path)
    original_len = len(df)
    df = df[df['id'] != matter_id]

    if len(df) == original_len:
        raise HTTPException(status_code=404, detail="Matter not found")

    df.to_csv(csv_path, index=False)

    return {"deleted": matter_id}
