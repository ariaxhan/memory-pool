"""
Export routes - CSV and JSON downloads.
"""
from fastapi import APIRouter
from fastapi.responses import StreamingResponse, JSONResponse
from typing import Optional
import sys
from pathlib import Path
import io

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from operations import ensure_data_files
import pandas as pd

router = APIRouter()

DATA_DIR = Path(__file__).parent.parent.parent / "data"


@router.get("/matter.csv")
async def export_matter_csv():
    """Export memory matter as CSV."""
    ensure_data_files()

    csv_path = DATA_DIR / "memory_matter.csv"
    if not csv_path.exists():
        return StreamingResponse(
            io.StringIO(""),
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=memory_matter.csv"}
        )

    df = pd.read_csv(csv_path)

    output = io.StringIO()
    df.to_csv(output, index=False)
    output.seek(0)

    return StreamingResponse(
        output,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=memory_matter.csv"}
    )


@router.get("/matter.json")
async def export_matter_json():
    """Export memory matter as JSON."""
    ensure_data_files()

    csv_path = DATA_DIR / "memory_matter.csv"
    if not csv_path.exists():
        return []

    df = pd.read_csv(csv_path)
    return df.fillna('').to_dict(orient='records')


@router.get("/synthesis.csv")
async def export_synthesis_csv():
    """Export synthesis outputs as CSV."""
    ensure_data_files()

    csv_path = DATA_DIR / "synthesis_outputs.csv"
    if not csv_path.exists():
        return StreamingResponse(
            io.StringIO(""),
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=synthesis_outputs.csv"}
        )

    df = pd.read_csv(csv_path)

    output = io.StringIO()
    df.to_csv(output, index=False)
    output.seek(0)

    return StreamingResponse(
        output,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=synthesis_outputs.csv"}
    )


@router.get("/synthesis.json")
async def export_synthesis_json():
    """Export synthesis outputs as JSON."""
    ensure_data_files()

    csv_path = DATA_DIR / "synthesis_outputs.csv"
    if not csv_path.exists():
        return []

    df = pd.read_csv(csv_path)
    return df.fillna('').to_dict(orient='records')
