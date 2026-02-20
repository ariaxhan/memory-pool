"""
Intelligence API: Sparks routes.

Serves spark data with preflight status from CollabVault AgentDB.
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
async def list_sparks():
    """
    List all sparks with latest preflight status.

    Returns array of sparks with:
    - id, title, content, status, confidence, created_at
    - latest_verdict, latest_preflight_at (from most recent preflight)
    """
    conn = get_db_connection()
    try:
        cursor = conn.cursor()

        # Join sparks with latest preflight per spark
        query = """
        SELECT
            s.id,
            s.title,
            s.content,
            s.status,
            s.confidence,
            s.created_at,
            s.thread,
            p.verdict as latest_verdict,
            p.run_at as latest_preflight_at
        FROM sparks s
        LEFT JOIN (
            SELECT spark_id, verdict, run_at,
                   ROW_NUMBER() OVER (PARTITION BY spark_id ORDER BY run_at DESC) as rn
            FROM preflights
        ) p ON s.id = p.spark_id AND p.rn = 1
        ORDER BY s.created_at DESC
        """

        cursor.execute(query)
        rows = cursor.fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()


@router.get("/{spark_id}")
async def get_spark(spark_id: int):
    """
    Get a single spark by ID with full details.

    Returns spark data without preflight details (use /sparks/{id}/preflight for that).
    """
    conn = get_db_connection()
    try:
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM sparks WHERE id = ?", (spark_id,))
        row = cursor.fetchone()

        if not row:
            raise HTTPException(status_code=404, detail="Spark not found")

        return dict(row)

    finally:
        conn.close()


@router.get("/{spark_id}/preflight")
async def get_spark_preflight(spark_id: int):
    """
    Get spark with full preflight analysis.

    Returns:
    - spark: {id, title, content, status, ...}
    - preflight: {verdict, verdict_reason, prior_art, active_builders, ...} or null
    """
    conn = get_db_connection()
    try:
        cursor = conn.cursor()

        # Get spark
        cursor.execute("SELECT * FROM sparks WHERE id = ?", (spark_id,))
        spark_row = cursor.fetchone()

        if not spark_row:
            raise HTTPException(status_code=404, detail="Spark not found")

        spark = dict(spark_row)

        # Get latest preflight
        cursor.execute(
            """
            SELECT * FROM preflights
            WHERE spark_id = ?
            ORDER BY run_at DESC
            LIMIT 1
            """,
            (spark_id,)
        )
        preflight_row = cursor.fetchone()

        preflight = dict(preflight_row) if preflight_row else None

        return {
            "spark": spark,
            "preflight": preflight
        }

    finally:
        conn.close()
