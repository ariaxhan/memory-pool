"""
Intelligence API: Engagement routes.

Tracks user actions (useful, noise, bookmark, archive) on intelligence items.
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import AGENTDB_PATH

router = APIRouter()


class EngagementCreate(BaseModel):
    item_type: str  # spark, preflight, player, source
    item_id: int
    action: str  # useful, noise, bookmark, archive


def get_db_connection():
    """Get connection to AgentDB."""
    try:
        conn = sqlite3.connect(AGENTDB_PATH)
        conn.row_factory = sqlite3.Row
        return conn
    except sqlite3.Error as e:
        raise HTTPException(status_code=500, detail=f"Database connection failed: {str(e)}")


@router.post("")
async def create_engagement(engagement: EngagementCreate):
    """
    Record user engagement action.

    Valid item_types: spark, preflight, player, source
    Valid actions: useful, noise, bookmark, archive
    """
    # Validate inputs
    valid_types = ['spark', 'preflight', 'player', 'source']
    valid_actions = ['useful', 'noise', 'bookmark', 'archive']

    if engagement.item_type not in valid_types:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid item_type. Must be one of: {', '.join(valid_types)}"
        )

    if engagement.action not in valid_actions:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid action. Must be one of: {', '.join(valid_actions)}"
        )

    conn = get_db_connection()
    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO engagement (item_type, item_id, action)
            VALUES (?, ?, ?)
            """,
            (engagement.item_type, engagement.item_id, engagement.action)
        )

        conn.commit()

        return {
            "success": True,
            "engagement_id": cursor.lastrowid
        }

    except sqlite3.Error as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

    finally:
        conn.close()


@router.get("")
async def list_engagement(item_type: str = None, item_id: int = None):
    """
    List engagement records with optional filters.

    Query params:
    - item_type: filter by item type
    - item_id: filter by item ID
    """
    conn = get_db_connection()
    try:
        cursor = conn.cursor()

        query = "SELECT * FROM engagement WHERE 1=1"
        params = []

        if item_type:
            query += " AND item_type = ?"
            params.append(item_type)

        if item_id:
            query += " AND item_id = ?"
            params.append(item_id)

        query += " ORDER BY action_at DESC"

        cursor.execute(query, params)
        rows = cursor.fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()
