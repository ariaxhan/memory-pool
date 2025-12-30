"""
Synthesis Output routes - CRUD operations for harvested insights.
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from datetime import date
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from operations import harvest_synthesis, ensure_data_files
import pandas as pd

router = APIRouter()

DATA_DIR = Path(__file__).parent.parent.parent / "data"


class SynthesisCreate(BaseModel):
    type: str  # medicine, material, fuel, toxin, unknown
    derived_from: str  # comma-separated matter IDs
    concentration: int  # 1-5
    label: str
    description: str
    application: str


class SynthesisUpdate(BaseModel):
    type: Optional[str] = None
    derived_from: Optional[str] = None
    concentration: Optional[int] = None
    label: Optional[str] = None
    description: Optional[str] = None
    application: Optional[str] = None


@router.get("")
async def list_synthesis(
    type: Optional[str] = None,
    sort_by: Optional[str] = "harvest_date",
    sort_order: Optional[str] = "desc"
):
    """List all synthesis outputs."""
    ensure_data_files()

    csv_path = DATA_DIR / "synthesis_outputs.csv"
    if not csv_path.exists():
        return []

    df = pd.read_csv(csv_path)
    if df.empty:
        return []

    # Filter by type
    if type:
        df = df[df['type'] == type]

    # Sorting
    if sort_by in df.columns:
        ascending = sort_order != "desc"
        df = df.sort_values(by=sort_by, ascending=ascending)

    return df.fillna('').to_dict(orient='records')


@router.get("/{synthesis_id}")
async def get_synthesis(synthesis_id: str):
    """Get a single synthesis output by ID."""
    ensure_data_files()

    csv_path = DATA_DIR / "synthesis_outputs.csv"
    if not csv_path.exists():
        raise HTTPException(status_code=404, detail="Synthesis not found")

    df = pd.read_csv(csv_path)
    synthesis = df[df['id'] == synthesis_id]

    if synthesis.empty:
        raise HTTPException(status_code=404, detail="Synthesis not found")

    return synthesis.fillna('').to_dict(orient='records')[0]


@router.post("")
async def create_synthesis(synthesis: SynthesisCreate):
    """Harvest a new synthesis output."""
    try:
        result = harvest_synthesis(
            synthesis_type=synthesis.type,
            derived_from=synthesis.derived_from,
            concentration=synthesis.concentration,
            label=synthesis.label,
            description=synthesis.description,
            application=synthesis.application
        )
        return result.to_dict()
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{synthesis_id}")
async def delete_synthesis(synthesis_id: str):
    """Delete a synthesis output."""
    ensure_data_files()

    csv_path = DATA_DIR / "synthesis_outputs.csv"
    if not csv_path.exists():
        raise HTTPException(status_code=404, detail="Synthesis not found")

    df = pd.read_csv(csv_path)
    original_len = len(df)
    df = df[df['id'] != synthesis_id]

    if len(df) == original_len:
        raise HTTPException(status_code=404, detail="Synthesis not found")

    df.to_csv(csv_path, index=False)

    return {"deleted": synthesis_id}
