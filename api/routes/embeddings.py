"""
Embedding management routes - index status, rebuild, sync.
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

router = APIRouter()

# Track rebuild status (module-level state)
_rebuild_status = {
    "in_progress": False,
    "progress": 0,
    "total": 0,
    "error": None,
    "last_result": None
}


@router.get("/status")
async def embedding_status():
    """
    Get embedding service status and sync info.

    Returns:
        initialized: Whether the embedding service is ready
        indexed_count: Number of memories in vector index
        csv_count: Number of memories in CSV
        in_sync: Whether counts match
        rebuild_in_progress: Whether a rebuild is running
    """
    try:
        from embeddings import embeddings

        status = embeddings.get_sync_status()
        status['rebuild_in_progress'] = _rebuild_status['in_progress']

        if _rebuild_status['in_progress']:
            status['rebuild_progress'] = {
                'current': _rebuild_status['progress'],
                'total': _rebuild_status['total']
            }

        if _rebuild_status['last_result']:
            status['last_rebuild'] = _rebuild_status['last_result']

        return status

    except ImportError:
        return {
            "initialized": False,
            "indexed_count": 0,
            "csv_count": 0,
            "in_sync": False,
            "error": "Embedding dependencies not installed (chromadb, sentence-transformers)"
        }
    except Exception as e:
        return {
            "initialized": False,
            "indexed_count": 0,
            "csv_count": 0,
            "in_sync": False,
            "error": str(e)
        }


@router.post("/rebuild")
async def rebuild_embeddings(background_tasks: BackgroundTasks):
    """
    Rebuild the entire embedding index from CSV.

    Runs in background. Use /status or /rebuild/progress to monitor.
    """
    global _rebuild_status

    if _rebuild_status['in_progress']:
        raise HTTPException(
            status_code=409,
            detail="Rebuild already in progress"
        )

    def do_rebuild():
        global _rebuild_status
        _rebuild_status = {
            "in_progress": True,
            "progress": 0,
            "total": 0,
            "error": None,
            "last_result": None
        }

        try:
            from embeddings import embeddings

            def progress_callback(current, total):
                global _rebuild_status
                _rebuild_status['progress'] = current
                _rebuild_status['total'] = total

            result = embeddings.rebuild_index(progress_callback)

            _rebuild_status['in_progress'] = False
            _rebuild_status['last_result'] = {
                'success': result['success'],
                'indexed': result['indexed'],
                'total': result['total'],
                'errors': len(result.get('errors', []))
            }

        except Exception as e:
            _rebuild_status['in_progress'] = False
            _rebuild_status['error'] = str(e)
            _rebuild_status['last_result'] = {
                'success': False,
                'error': str(e)
            }

    background_tasks.add_task(do_rebuild)

    return {
        "started": True,
        "message": "Rebuild started in background. Check /status for progress."
    }


@router.get("/rebuild/progress")
async def rebuild_progress():
    """Get current rebuild progress."""
    return {
        "in_progress": _rebuild_status['in_progress'],
        "progress": _rebuild_status['progress'],
        "total": _rebuild_status['total'],
        "error": _rebuild_status['error'],
        "last_result": _rebuild_status['last_result']
    }


@router.post("/initialize")
async def initialize_embeddings():
    """
    Initialize the embedding service.

    Triggers lazy initialization of ChromaDB and model loading.
    First call will download the model (~80MB) if not cached.
    """
    try:
        from embeddings import embeddings

        if embeddings.is_available():
            status = embeddings.get_sync_status()
            return {
                "initialized": True,
                "indexed_count": status['indexed_count'],
                "csv_count": status['csv_count'],
                "in_sync": status['in_sync']
            }
        else:
            return {
                "initialized": False,
                "error": "Failed to initialize embedding service"
            }

    except ImportError as e:
        raise HTTPException(
            status_code=500,
            detail=f"Missing dependencies: {e}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Initialization failed: {e}"
        )
