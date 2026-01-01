"""
Settings routes - manage configuration and people list.
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional, List, Dict
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from data.access import data
from data.profiles import generate_profile, get_profile, get_all_profiles

router = APIRouter()


class PersonRequest(BaseModel):
    name: str


class AliasRequest(BaseModel):
    alias: str
    canonical: str


@router.get("/people")
async def get_people():
    """Get the managed list of people."""
    people_data = data.get_people_with_aliases()
    return {
        "people": people_data.get("people", []),
        "aliases": people_data.get("aliases", {})
    }


@router.get("/people/details")
async def get_people_details():
    """Get people with memory counts and sample memories."""
    return {"people": data.get_people_with_counts()}


@router.get("/people/{name}/memories")
async def get_person_memories(name: str, limit: int = 50):
    """Get all memories for a specific person."""
    memories = data.get_memories_for_person(name, limit=limit)
    return {
        "person": name,
        "count": len(memories),
        "memories": memories
    }


@router.post("/people")
async def add_person(request: PersonRequest):
    """Add a person to the managed list."""
    if not request.name.strip():
        raise HTTPException(status_code=400, detail="Name cannot be empty")

    success = data.add_person(request.name)
    if success:
        return {"message": f"Added {request.name}", "people": data.get_people()}
    return {"message": f"{request.name} already exists", "people": data.get_people()}


@router.delete("/people/{name}")
async def remove_person(name: str):
    """Remove a person from the managed list."""
    success = data.remove_person(name)
    if success:
        return {"message": f"Removed {name}", "people": data.get_people()}
    raise HTTPException(status_code=404, detail=f"Person '{name}' not found")


@router.post("/people/alias")
async def add_alias(request: AliasRequest):
    """Add an alias mapping to a canonical name."""
    if not request.alias.strip() or not request.canonical.strip():
        raise HTTPException(status_code=400, detail="Alias and canonical name required")

    success = data.add_alias(request.alias, request.canonical)
    if success:
        people_data = data.get_people_with_aliases()
        return {
            "message": f"Added alias {request.alias} -> {request.canonical}",
            "aliases": people_data.get("aliases", {})
        }
    raise HTTPException(status_code=400, detail="Failed to add alias")


@router.delete("/people/alias/{alias}")
async def remove_alias(alias: str):
    """Remove an alias."""
    success = data.remove_alias(alias)
    if success:
        people_data = data.get_people_with_aliases()
        return {
            "message": f"Removed alias {alias}",
            "aliases": people_data.get("aliases", {})
        }
    raise HTTPException(status_code=404, detail=f"Alias '{alias}' not found")


# ===== PROFILES =====

@router.get("/profiles")
async def get_profiles():
    """Get all person profiles."""
    return {"profiles": get_all_profiles()}


@router.get("/profiles/{name}")
async def get_person_profile(name: str):
    """Get profile for a specific person."""
    profile = get_profile(name)
    if profile:
        return {"person": name, "profile": profile}
    return {"person": name, "profile": None}


@router.post("/profiles/{name}/generate")
async def generate_person_profile(name: str, background_tasks: BackgroundTasks):
    """Generate or regenerate profile for a person."""
    # Run in background for faster response
    profile = generate_profile(name, force=True)
    if profile:
        return {"person": name, "profile": profile, "status": "generated"}
    return {"person": name, "profile": None, "status": "no_memories"}
