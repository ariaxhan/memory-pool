"""
Prediction routes - Train models and make predictions.
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from predict import PoolPredictor

router = APIRouter()


class TrainRequest(BaseModel):
    target: str  # pool_health, synthesis_type, or all


class PredictHealthRequest(BaseModel):
    days_back: int = 7


class PredictSynthesisRequest(BaseModel):
    matter_ids: List[str]


@router.post("/train")
async def train_models(request: TrainRequest):
    """Train predictive models."""
    predictor = PoolPredictor()
    results = {}

    if request.target not in ['pool_health', 'synthesis_type', 'all']:
        raise HTTPException(status_code=400, detail="Invalid target. Must be pool_health, synthesis_type, or all")

    try:
        if request.target in ['pool_health', 'all']:
            result = predictor.train_pool_health()
            results['pool_health'] = result

        if request.target in ['synthesis_type', 'all']:
            result = predictor.train_synthesis_type()
            results['synthesis_type'] = result

        # Check if any training failed
        for model_name, result in results.items():
            if not result['success']:
                raise HTTPException(status_code=400, detail=result['error'])

        return {
            "success": True,
            "results": results
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/predict/health")
async def predict_health(request: PredictHealthRequest):
    """Predict pool health from recent memories."""
    try:
        predictor = PoolPredictor()
        result = predictor.predict_health(days_back=request.days_back)

        if not result['success']:
            raise HTTPException(status_code=400, detail=result['error'])

        return result

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/predict/synthesis")
async def predict_synthesis(request: PredictSynthesisRequest):
    """Predict synthesis type from memory matter IDs."""
    try:
        predictor = PoolPredictor()
        result = predictor.predict_synthesis(matter_ids=request.matter_ids)

        if not result['success']:
            raise HTTPException(status_code=400, detail=result['error'])

        return result

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/models/status")
async def model_status():
    """Check which models are trained and available."""
    from pathlib import Path

    DATA_DIR = Path(__file__).parent.parent.parent / "data"
    MODEL_POOL_HEALTH = DATA_DIR / "model_pool_health.pkl"
    MODEL_SYNTHESIS_TYPE = DATA_DIR / "model_synthesis_type.pkl"

    return {
        "pool_health": {
            "trained": MODEL_POOL_HEALTH.exists(),
            "path": str(MODEL_POOL_HEALTH) if MODEL_POOL_HEALTH.exists() else None
        },
        "synthesis_type": {
            "trained": MODEL_SYNTHESIS_TYPE.exists(),
            "path": str(MODEL_SYNTHESIS_TYPE) if MODEL_SYNTHESIS_TYPE.exists() else None
        }
    }
