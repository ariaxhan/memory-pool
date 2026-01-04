"""
Configuration routes - user settings and preferences.

Manages user name, tracked relationships, and other preferences.
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from config import (
    load_config,
    save_config,
    get_user_name,
    set_user_name,
    get_relationship_names,
    set_relationship_names,
    add_relationship_name,
    remove_relationship_name,
    is_setup_complete,
    mark_setup_complete,
    reset_config
)

router = APIRouter()


class UserNameRequest(BaseModel):
    name: str


class RelationshipNamesRequest(BaseModel):
    names: List[str]


class AddRelationshipRequest(BaseModel):
    name: str


class FullConfigRequest(BaseModel):
    user_name: Optional[str] = None
    relationship_names: Optional[List[str]] = None


@router.get("/")
async def get_config():
    """Get the full user configuration."""
    config = load_config()
    return {
        "user_name": config.get("user_name", ""),
        "relationship_names": config.get("relationship_names", []),
        "setup_complete": config.get("setup_complete", False),
        "theme": config.get("theme", "void")
    }


@router.put("/")
async def update_config(request: FullConfigRequest):
    """Update user configuration."""
    if request.user_name is not None:
        set_user_name(request.user_name)

    if request.relationship_names is not None:
        set_relationship_names(request.relationship_names)

    return await get_config()


@router.get("/user-name")
async def get_user_name_endpoint():
    """Get the configured user name."""
    return {"user_name": get_user_name()}


@router.put("/user-name")
async def set_user_name_endpoint(request: UserNameRequest):
    """Set the user's name."""
    set_user_name(request.name)
    return {"user_name": get_user_name(), "success": True}


@router.get("/relationships")
async def get_relationships():
    """Get tracked relationship names."""
    return {"names": get_relationship_names()}


@router.put("/relationships")
async def set_relationships(request: RelationshipNamesRequest):
    """Set the list of tracked relationship names."""
    set_relationship_names(request.names)
    return {"names": get_relationship_names(), "success": True}


@router.post("/relationships")
async def add_relationship(request: AddRelationshipRequest):
    """Add a name to tracked relationships."""
    add_relationship_name(request.name)
    return {"names": get_relationship_names(), "success": True}


@router.delete("/relationships/{name}")
async def remove_relationship(name: str):
    """Remove a name from tracked relationships."""
    remove_relationship_name(name)
    return {"names": get_relationship_names(), "success": True}


@router.get("/setup-status")
async def get_setup_status():
    """Check if initial setup has been completed."""
    return {"setup_complete": is_setup_complete()}


@router.post("/setup-complete")
async def complete_setup():
    """Mark initial setup as complete."""
    mark_setup_complete()
    return {"setup_complete": True, "success": True}


@router.post("/reset")
async def reset_configuration():
    """Reset all configuration to defaults."""
    reset_config()
    return {"success": True, "message": "Configuration reset to defaults"}
