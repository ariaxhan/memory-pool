"""
Intelligence API: Preflights routes.

Serves preflight check data from CollabVault AgentDB.
"""
from fastapi import APIRouter, HTTPException
import sqlite3
import sys
from pathlib import Path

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
async def list_preflights(spark_id: int = None):
    """
    List all preflight checks with optional filtering by spark_id.

    Query params:
    - spark_id: filter to preflights for a specific spark
    """
    conn = get_db_connection()
    try:
        cursor = conn.cursor()

        query = "SELECT * FROM preflights WHERE 1=1"
        params = []

        if spark_id:
            query += " AND spark_id = ?"
            params.append(spark_id)

        query += " ORDER BY run_at DESC"

        cursor.execute(query, params)
        rows = cursor.fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()


@router.get("/{preflight_id}")
async def get_preflight(preflight_id: int):
    """
    Get a single preflight by ID.
    """
    conn = get_db_connection()
    try:
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM preflights WHERE id = ?", (preflight_id,))
        row = cursor.fetchone()

        if not row:
            raise HTTPException(status_code=404, detail="Preflight not found")

        return dict(row)

    finally:
        conn.close()
