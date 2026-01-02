# Embedding Service

Vector search for semantic memory retrieval. CSV remains source of truth; ChromaDB is a derived index.

## Quick Start

```bash
# Install dependencies
pip install chromadb sentence-transformers

# Build index (first run downloads ~80MB model)
python pool.py embed

# Check status
python pool.py embed --status

# Force rebuild
python pool.py embed --force
```

## Architecture

```
embeddings.py (singleton service)
    |
    +-- ChromaDB (./data/chroma_db/)
    |       Persistent vector storage
    |       Cosine similarity search
    |
    +-- SentenceTransformer (all-MiniLM-L6-v2)
            384-dimensional embeddings
            ~80MB model, runs locally
```

## How It Works

1. **On memory creation** (`operations.py:feed_memory`):
   - Memory saved to CSV (source of truth)
   - Embedding generated and stored in ChromaDB (non-blocking)

2. **On search** (`data/access.py`):
   - Query text embedded using same model
   - ChromaDB finds nearest neighbors by cosine similarity
   - Results filtered by metadata (layer, toxicity, etc.)

3. **On bacteria discovery** (`bacteria.py`):
   - `discover_semantic_clusters()` finds related memories by meaning
   - `compute_semantic_coherence()` ranks clusters by internal similarity

## Integration Points

| Location | Usage |
|----------|-------|
| `operations.py:feed_memory()` | Auto-embeds new memories |
| `data/access.py:semantic_search()` | Primary search method |
| `data/access.py:find_similar_memories()` | Find related entries |
| `api/routes/ingest.py:analyze_text()` | Context retrieval for parsing |
| `api/routes/chat.py:build_smart_context()` | Memory injection for chat |
| `bacteria.py` | Semantic clustering + ranking |

## API Endpoints

```
POST /api/matter/search/semantic
  body: { query, limit?, layer?, min_toxicity?, max_toxicity? }

POST /api/matter/search/hybrid
  body: { query, limit?, semantic_weight? }

GET  /api/matter/{id}/similar?limit=5

GET  /api/embeddings/status
POST /api/embeddings/rebuild
```

## Frontend

`FilterBar.svelte` provides unified search:
- **Auto mode (A)**: Detects query type automatically
- **Keyword mode (K)**: Exact text matching
- **Semantic mode (S)**: Meaning-based search

Heuristics for auto-detection:
- Question words (what, how, why) = semantic
- 4+ word phrases = semantic
- Special operators (", *, @, #) = keyword
- Short queries = keyword

## Graceful Degradation

All semantic features fall back to keyword search if:
- ChromaDB not installed
- Model not downloaded
- Index not built
- Any runtime error

No user action required - the system self-heals.

## Files

| File | Purpose |
|------|---------|
| `embeddings.py` | Core singleton service |
| `api/routes/embeddings.py` | Management API |
| `data/chroma_db/` | Persistent vector store |
| `frontend/.../FilterBar.svelte` | Unified search UI |

## Rebuild Triggers

Rebuild the index when:
- First install: `python pool.py embed`
- After bulk CSV import
- If sync status shows mismatch
- After upgrading embedding model
