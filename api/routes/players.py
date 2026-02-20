"""
Intelligence API: Players routes.

Serves player (people, orgs, projects) data from CollabVault AgentDB.
"""
from fastapi import APIRouter, HTTPException
import sqlite3
import sys
from pathlib import Path
from collections import defaultdict

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import AGENTDB_PATH

router = APIRouter()


def get_db_connection():
    """Get connection to AgentDB."""
    try:
        conn = sqlite3.connect(AGENTDB_PATH)
        conn.row_factory = sqlite3.Row
        return conn
    except sqlite3.Error as e:
        raise HTTPException(status_code=500, detail=f"Database connection failed: {str(e)}")


@router.get("")
async def list_players():
    """
    List all players grouped by domain.

    Returns:
    {
        "domain1": [players],
        "domain2": [players],
        ...
    }
    """
    conn = get_db_connection()
    try:
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM players ORDER BY domain, name")
        rows = cursor.fetchall()

        # Group by domain
        grouped = defaultdict(list)
        for row in rows:
            player = dict(row)
            domain = player.get('domain') or 'uncategorized'
            grouped[domain].append(player)

        return dict(grouped)

    finally:
        conn.close()


@router.get("/{player_id}")
async def get_player(player_id: int):
    """
    Get a single player by ID.
    """
    conn = get_db_connection()
    try:
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM players WHERE id = ?", (player_id,))
        row = cursor.fetchone()

        if not row:
            raise HTTPException(status_code=404, detail="Player not found")

        return dict(row)

    finally:
        conn.close()
