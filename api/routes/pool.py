"""
Pool State routes - observation and health monitoring.
"""
from fastapi import APIRouter
from typing import Optional
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from operations import observe_pool, ensure_data_files
import pandas as pd

router = APIRouter()

DATA_DIR = Path(__file__).parent.parent.parent / "data"


@router.get("/state")
async def get_pool_state():
    """Get current pool state (triggers observation)."""
    try:
        state = observe_pool()
        return state.to_dict()
    except Exception as e:
        # Log the error for debugging
        import traceback
        print(f"Error in observe_pool: {e}")
        print(traceback.format_exc())
        # Return empty state if no data yet
        return {
            "snapshot_date": None,
            "health": "dissociated",
            "matter_count": 0,
            "active_synthesis": "",
            "distress_signals": f"Error: {str(e)}",
            "contamination": ""
        }


@router.get("/history")
async def get_pool_history(limit: Optional[int] = 10):
    """Get pool state history."""
    ensure_data_files()

    csv_path = DATA_DIR / "pool_states.csv"
    if not csv_path.exists():
        return []

    df = pd.read_csv(csv_path)
    if df.empty:
        return []

    # Sort by date descending
    df = df.sort_values(by='snapshot_date', ascending=False)

    if limit:
        df = df.head(limit)

    return df.fillna('').to_dict(orient='records')


@router.get("/stats")
async def get_pool_stats():
    """Get aggregate pool statistics."""
    ensure_data_files()

    matter_path = DATA_DIR / "memory_matter.csv"
    synthesis_path = DATA_DIR / "synthesis_outputs.csv"

    stats = {
        "matter_count": 0,
        "synthesis_count": 0,
        "avg_toxicity": 0,
        "avg_nutrient": 0,
        "layer_distribution": {},
        "type_distribution": {},
        "decay_distribution": {}
    }

    # Matter stats
    if matter_path.exists():
        df = pd.read_csv(matter_path)
        if not df.empty:
            stats["matter_count"] = int(len(df))
            stats["avg_toxicity"] = float(round(df['toxicity'].mean(), 2))
            stats["avg_nutrient"] = float(round(df['nutrient_density'].mean(), 2))

            # Layer distribution
            all_layers = []
            for layers in df['layers'].dropna():
                all_layers.extend(layers.split('|'))
            stats["layer_distribution"] = {k: int(v) for k, v in pd.Series(all_layers).value_counts().items()}

            # Decay distribution
            stats["decay_distribution"] = {k: int(v) for k, v in df['decay_state'].value_counts().items()}

    # Synthesis stats
    if synthesis_path.exists():
        df = pd.read_csv(synthesis_path)
        if not df.empty:
            stats["synthesis_count"] = int(len(df))
            stats["type_distribution"] = {k: int(v) for k, v in df['type'].value_counts().items()}

    return stats
