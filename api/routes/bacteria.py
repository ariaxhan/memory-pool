"""
Bacteria routes - autonomous synthesis discovery and processing.
"""

from fastapi import APIRouter, HTTPException, Body
from typing import List, Dict, Optional
from pydantic import BaseModel
import sys
from pathlib import Path

# Add parent directory to path to import bacteria module
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from bacteria import discover_synthesis_opportunities
from synthesize_with_llm import synthesize_matter, save_synthesis

router = APIRouter(prefix="/bacteria", tags=["bacteria"])


class SynthesisRequest(BaseModel):
    matter_ids: List[str]


@router.get("/discover")
async def discover_opportunities(limit: int = 20) -> Dict:
    """
    Bacteria discover synthesis opportunities.

    Returns clusters of memory matter ready for synthesis.
    """
    try:
        opportunities = discover_synthesis_opportunities(limit=limit)

        return {
            "count": len(opportunities),
            "opportunities": opportunities
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/synthesize")
async def run_synthesis(request: SynthesisRequest) -> Dict:
    """
    Run bacteria synthesis on specified matter IDs.

    Args:
        request: Synthesis request with matter_ids

    Returns:
        Synthesis result
    """
    try:
        # Synthesize using LLM
        synthesis = synthesize_matter(request.matter_ids)

        # Save to CSV
        synthesis_id = save_synthesis(synthesis)

        return {
            "success": True,
            "synthesis_id": synthesis_id,
            "synthesis": {
                **synthesis,
                "id": synthesis_id
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/synthesize-batch")
async def run_batch_synthesis(limit: int = 5) -> Dict:
    """
    Bacteria autonomously discover and synthesize multiple clusters.

    Args:
        limit: Maximum number of syntheses to create

    Returns:
        Batch synthesis results
    """
    try:
        # Discover opportunities
        opportunities = discover_synthesis_opportunities(limit=limit * 2)  # Get extra to account for failures

        results = []
        errors = []

        for opp in opportunities[:limit]:
            try:
                matter_ids = opp["matter_ids"]

                # Synthesize
                synthesis = synthesize_matter(matter_ids)
                synthesis_id = save_synthesis(synthesis)

                results.append({
                    "synthesis_id": synthesis_id,
                    "matter_ids": matter_ids,
                    "type": synthesis["type"],
                    "label": synthesis["label"]
                })

            except Exception as e:
                errors.append({
                    "matter_ids": opp["matter_ids"],
                    "error": str(e)
                })

                # Continue to next opportunity
                continue

        return {
            "success": True,
            "count": len(results),
            "results": results,
            "errors": errors
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status")
async def bacteria_status() -> Dict:
    """
    Get bacteria status - how many opportunities exist.
    """
    try:
        opportunities = discover_synthesis_opportunities(limit=100)

        return {
            "active": len(opportunities) > 0,
            "opportunity_count": len(opportunities),
            "ready_to_synthesize": len(opportunities)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
