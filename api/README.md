# Synthesis Pool API

FastAPI backend for the personal data archaeology system. Serves the Synthesis Pool data to the frontend interface and provides advanced AI-powered analysis capabilities.

## Overview

This API provides comprehensive endpoints for:
- **Memory Management** - Read, write, and search memory matter
- **Synthesis Operations** - Create and manage synthesis outputs
- **Pool State & Statistics** - Query pool health and metrics
- **Data Export** - CSV/JSON export capabilities
- **AI-Powered Chat** - Conversational interface with memory context
- **Advanced Insights** - Relationship dynamics, cyclical patterns, layer analysis
- **Oracle Modes** - 7 deep analysis modes for pattern interrogation
- **Vision Processing** - Image analysis and memory extraction
- **Spotify Integration** - Music listening history analysis
- **Bacteria System** - Autonomous synthesis discovery
- **Predictive Models** - Train and predict pool health
- **Smart Ingestion** - LLM-powered memory parsing with context

The API reads from and writes to CSV files in `/data/`, making it compatible with both the CLI tool (`pool.py` in project root) and the web interface.

## Quick Start

### Prerequisites

- Python 3.11+
- Virtual environment (recommended)

### Installation

```bash
# From project root, activate virtual environment
source venv/bin/activate

# Install API dependencies
cd api
pip install -r requirements.txt
```

### Running the API

```bash
# From the api/ directory
python -m uvicorn main:app --reload --port 8000
```

Or from project root:

```bash
cd api && python -m uvicorn main:app --reload --port 8000
```

The API will be available at: `http://localhost:8000`

API documentation: `http://localhost:8000/docs` (interactive Swagger UI)

## Dependencies

Core dependencies:
- **FastAPI** - Modern web framework for building APIs
- **Uvicorn** - ASGI server for running FastAPI
- **Pandas** - CSV data manipulation
- **python-multipart** - File upload support

Optional AI/ML dependencies:
- **Pillow & pillow-heif** - Image processing for vision features
- **ChromaDB** - Vector database for semantic search
- **sentence-transformers** - Embedding generation for semantic search

See `requirements.txt` for specific versions.

## Architecture

```
api/
├── main.py              # FastAPI app initialization, CORS config
├── requirements.txt     # API-specific dependencies
└── routes/
    ├── matter.py        # Memory matter CRUD endpoints
    ├── synthesis.py     # Synthesis output management
    ├── pool.py          # Pool state and statistics
    ├── export.py        # CSV/JSON export
    ├── chat.py          # AI chat with memory context
    ├── insights.py      # Relationship/cyclical/layer analysis
    ├── oracle.py        # 7 deep analysis modes
    ├── ingest.py        # Smart memory parsing with LLM
    ├── vision.py        # Image processing and analysis
    ├── spotify.py       # Music listening history integration
    ├── bacteria.py      # Autonomous synthesis discovery
    ├── predict.py       # Predictive model training/inference
    ├── embeddings.py    # Vector index management
    ├── settings.py      # People and configuration management
    └── config.py        # User settings and preferences
```

The API imports core functionality from the project root:
- `models.py` - Data classes and validation
- `operations.py` - Core business logic
- `data/access.py` - Unified data access layer
- `llm/` - LLM client and prompts
- `embeddings.py` - Semantic search with ChromaDB
- `bacteria.py` - Autonomous synthesis discovery
- `predict.py` - ML model training and prediction
- `vision_jobs.py` - Image processing job management
- `spotify/` - Spotify integration modules

## API Endpoints

### Health Check

```
GET /api/health
```

Returns API status and pool health.

---

## Core Data Endpoints

### Memory Matter

```
GET    /api/matter           # List all matter (with optional filters)
POST   /api/matter           # Create single matter entry
POST   /api/matter/import    # Bulk import from CSV
GET    /api/matter/{id}      # Get single matter by ID
PUT    /api/matter/{id}      # Update matter entry
DELETE /api/matter/{id}      # Delete matter entry
```

**Query Parameters for GET /api/matter:**
- `layer` - Filter by layer (work, self, relational, environmental, financial)
- `tag` - Filter by tag
- `min_toxicity` / `max_toxicity` - Filter by toxicity range (0-5)
- `min_nutrient` / `max_nutrient` - Filter by nutrient density range (0-5)
- `after` / `before` - Filter by date range (YYYY-MM-DD)
- `source` - Filter by source type (journal, recall, artifact, external)

### Synthesis Outputs

```
GET    /api/synthesis        # List all synthesis outputs
POST   /api/synthesis        # Create synthesis output
GET    /api/synthesis/{id}   # Get single synthesis by ID
DELETE /api/synthesis/{id}   # Delete synthesis output
```

### Pool State

```
GET /api/pool/state           # Current pool state
GET /api/pool/history         # Pool state history (all snapshots)
GET /api/pool/stats           # Aggregate statistics
```

**Stats include:**
- Total matter count
- Layer distribution
- Toxicity/nutrient averages
- Recent activity summary
- Top tags

### Export

```
GET /api/export/matter.csv       # Export matter as CSV
GET /api/export/matter.json      # Export matter as JSON
GET /api/export/synthesis.csv    # Export synthesis as CSV
GET /api/export/synthesis.json   # Export synthesis as JSON
```

---

## AI-Powered Features

### Chat Interface

Conversational interface with smart memory context injection.

```
POST   /api/chat                    # Main chat endpoint
GET    /api/chat/status             # Check if Ollama is running
GET    /api/chat/commands           # List slash commands
GET    /api/chat/guided-prompts     # Get guided prompt templates
POST   /api/chat/guided/{key}       # Execute guided prompt
GET    /api/chat/context-data       # Get autocomplete data
POST   /api/chat/debug-parse        # Debug message parsing
```

**Features:**
- Slash commands (`/help`, `/search`, `/memory`, `/pool`, `/stats`, etc.)
- @ mentions for context (`@person:name`, `@layer:work`, `@toxic`, etc.)
- LLM-powered context analysis
- Session-level focus filters
- Smart semantic search integration

**Example Chat Request:**
```json
{
  "messages": [
    {"role": "user", "content": "What patterns do I have with @person:Sarah?"}
  ],
  "smart_context": true,
  "memory_limit": 20
}
```

### Smart Ingestion

LLM-powered memory parsing with automatic context retrieval.

```
POST   /api/ingest/analyze     # Quick entity extraction + context
POST   /api/ingest/parse       # Full LLM parsing with context
POST   /api/ingest/save        # Save confirmed entries
GET    /api/ingest/status      # Check availability
```

**3-Step Flow:**
1. **Analyze** - Extract entities, find relevant context
2. **Parse** - LLM structures the memory with full context
3. **Save** - Confirm and save to pool

### Advanced Insights

Relationship dynamics, cyclical patterns, and layer analysis.

```
GET    /api/insights/relationships/{person}  # Analyze relationship dynamics
GET    /api/insights/relationships           # List all people
GET    /api/insights/cycles?month={1-12}     # Cyclical/seasonal patterns
GET    /api/insights/layer-analysis          # Life domain balance
GET    /api/insights/synthesis/{id}/healing  # Healing pathway for synthesis
```

**Relationship Analysis includes:**
- Relationship arc over time
- Attachment patterns
- Recurring dynamics
- Emotional charge (toxicity vs nourishment)

**Cyclical Analysis identifies:**
- Seasonal patterns
- Recurring themes by month
- Year-over-year comparisons

**Layer Analysis reveals:**
- Domain imbalances (work, self, relational, etc.)
- Dominant and neglected areas
- Life focus patterns

### Oracle - Deep Analysis Modes

7 specialized analysis modes for deep memory interrogation.

```
GET    /api/oracle/stats                # Pre-computed stats for Oracle UI
POST   /api/oracle/pattern              # Mode 1: Pattern Interrogator
POST   /api/oracle/temporal             # Mode 2: Temporal Anomaly Hunter
POST   /api/oracle/entity               # Mode 3: Entity Trajectory Mapper
POST   /api/oracle/compression          # Mode 4: Compression Point Archaeology
POST   /api/oracle/nutrient             # Mode 5: Nutrient Extraction Maximizer
POST   /api/oracle/synthesis            # Mode 6: Synthesis Reactor
POST   /api/oracle/behavioral           # Mode 7: Behavioral Oracle
GET    /api/oracle/status               # Check availability
```

**Oracle Modes:**
1. **Pattern Interrogator** - Find contradictions/evolutions in patterns
2. **Temporal Anomaly Hunter** - Investigate blank periods
3. **Entity Trajectory Mapper** - Trace relationship arcs
4. **Compression Point Archaeology** - Excavate wound origins
5. **Nutrient Extraction Maximizer** - Extract more from insights
6. **Synthesis Reactor** - Combine syntheses for new insights
7. **Behavioral Oracle** - Predict future behavior from patterns

---

## Integration Features

### Vision Processing

Image analysis and memory extraction from photos.

```
POST   /api/vision/process              # Upload and process images
GET    /api/vision/status/{job_id}      # Get processing status
GET    /api/vision/jobs                 # List all jobs
POST   /api/vision/synthesize/{job_id}  # Batch synthesis
GET    /api/vision/export/{job_id}      # Export as CSV
POST   /api/vision/save/{job_id}        # Save to pool
GET    /api/vision/capabilities         # Check capabilities
DELETE /api/vision/jobs/{job_id}        # Delete job
```

**Supported Formats:** JPEG, PNG, HEIC, HEIF

**Processing Flow:**
1. Upload images → Returns `job_id`
2. Poll `/status/{job_id}` for progress
3. Optional: Generate batch synthesis
4. Export to CSV or save directly to pool

### Spotify Integration

Music listening history analysis and memory generation.

```
GET    /api/spotify/status              # Connection status
POST   /api/spotify/credentials         # Set API credentials
GET    /api/spotify/auth/url            # Get OAuth URL
GET    /api/spotify/callback            # OAuth callback
POST   /api/spotify/disconnect          # Disconnect account
POST   /api/spotify/process             # Process from API
POST   /api/spotify/process/json        # Process uploaded JSON
GET    /api/spotify/progress            # Get progress
GET    /api/spotify/results             # Get results
POST   /api/spotify/cancel              # Cancel processing
```

**Two Processing Modes:**
1. **API Mode** - Fetch directly from Spotify (last 50 tracks)
2. **JSON Upload** - Process Extended Streaming History export

**Generates:**
- Daily listening analyses
- Temporal synthesis reports
- Mood and energy patterns
- Listening behavior insights

---

## Autonomous Systems

### Bacteria - Autonomous Synthesis

Bacteria autonomously discover and synthesize memory clusters.

```
GET    /api/bacteria/discover           # Find synthesis opportunities
POST   /api/bacteria/synthesize         # Synthesize specific matter IDs
POST   /api/bacteria/synthesize-batch   # Auto-discover and synthesize
GET    /api/bacteria/status             # Get bacteria status
```

**How it works:**
1. Bacteria scan the pool for related memories
2. Cluster by semantic similarity and temporal proximity
3. Generate synthesis opportunities
4. Execute synthesis with LLM

### Predictive Models

Train ML models and make predictions about pool health.

```
POST   /api/predict/train               # Train models
POST   /api/predict/health              # Predict pool health
POST   /api/predict/synthesis           # Predict synthesis type
GET    /api/predict/models/status       # Check trained models
```

**Models:**
- **Pool Health** - Predict health from recent memories
- **Synthesis Type** - Predict synthesis type from matter IDs

---

## System Management

### Embeddings / Semantic Search

Manage vector index for semantic search capabilities.

```
GET    /api/embeddings/status           # Index status and sync info
POST   /api/embeddings/rebuild          # Rebuild entire index
GET    /api/embeddings/rebuild/progress # Rebuild progress
POST   /api/embeddings/initialize       # Initialize service
```

**Requires:** ChromaDB and sentence-transformers

### Settings

Manage people list and configuration.

```
GET    /api/settings/people                    # Get managed people list
GET    /api/settings/people/details            # People with memory counts
GET    /api/settings/people/{name}/memories    # Memories for person
POST   /api/settings/people                    # Add person
DELETE /api/settings/people/{name}             # Remove person
POST   /api/settings/people/alias              # Add alias
DELETE /api/settings/people/alias/{alias}      # Remove alias
GET    /api/settings/profiles                  # Get all profiles
GET    /api/settings/profiles/{name}           # Get person profile
POST   /api/settings/profiles/{name}/generate  # Generate profile
```

### Configuration

User settings and preferences.

```
GET    /api/config/                     # Get full config
PUT    /api/config/                     # Update config
GET    /api/config/user-name            # Get user name
PUT    /api/config/user-name            # Set user name
GET    /api/config/relationships        # Get tracked relationships
PUT    /api/config/relationships        # Set relationships
POST   /api/config/relationships        # Add relationship
DELETE /api/config/relationships/{name} # Remove relationship
GET    /api/config/setup-status         # Check setup status
POST   /api/config/setup-complete       # Mark setup complete
POST   /api/config/reset                # Reset configuration
```

## Data Flow

1. **Data Storage**: CSV files in `/data/`
   - `memory_matter.csv`
   - `synthesis_outputs.csv`
   - `pool_states.csv`

2. **API Layer**: Reads/writes CSV using Pandas via `operations.py`

3. **Frontend**: Svelte app consumes API endpoints

4. **CLI Tool**: Shares the same CSV files, can be used alongside API

## CORS Configuration

The API is configured to accept requests from:
- `http://localhost:5173` (Vite dev server)
- `http://127.0.0.1:5173`

For production deployment, update `allow_origins` in `main.py`.

## Integration with Frontend

The frontend (in `/frontend`) connects to this API at `http://localhost:8000/api/*`.

Both frontend and API must be running:
1. **API**: `cd api && python -m uvicorn main:app --reload --port 8000`
2. **Frontend**: `cd frontend && npm run dev`

## Development

### Running with Auto-reload

```bash
cd api
python -m uvicorn main:app --reload --port 8000
```

Changes to Python files will automatically restart the server.

### Testing Endpoints

Use the interactive API docs at `http://localhost:8000/docs` to test endpoints.

Or use curl:

```bash
# Health check
curl http://localhost:8000/api/health

# List matter
curl http://localhost:8000/api/matter

# Get pool stats
curl http://localhost:8000/api/pool/stats

# Export matter as CSV
curl http://localhost:8000/api/export/matter.csv -o memory_matter.csv
```

## Prerequisites for AI Features

### Ollama (Required for Chat, Insights, Oracle, Ingestion)

Most AI-powered features require Ollama to be running locally:

```bash
# Install Ollama
brew install ollama  # macOS
# or download from https://ollama.ai

# Start Ollama server
ollama serve

# Pull required model (llama3.2 recommended)
ollama pull llama3.2
```

**Check availability:**
```bash
curl http://localhost:8000/api/chat/status
```

### ChromaDB (Optional - for Semantic Search)

Semantic search features require ChromaDB and sentence-transformers:

```bash
pip install chromadb sentence-transformers
```

**Initialize embeddings:**
```bash
curl -X POST http://localhost:8000/api/embeddings/initialize
```

### Vision Models (Optional - for Image Processing)

Vision features require Ollama with vision-capable models:

```bash
ollama pull llama3.2-vision
```

## Common Issues

### Ollama Not Running

**Issue**: Chat/Insights/Oracle endpoints return "not available"

**Solution**:
```bash
# Start Ollama
ollama serve

# Verify it's running
curl http://localhost:11434/api/tags
```

### Import Error: Cannot Import Operations

**Issue**: API can't find `operations.py` or `models.py`

**Solution**: The API adds the parent directory to Python path. Make sure you're running from the `api/` directory or that the project structure is intact.

### CORS Errors

**Issue**: Frontend can't connect to API

**Solution**:
- Verify API is running on port 8000
- Verify frontend is running on port 5173
- Check CORS origins in `main.py`

### CSV File Not Found

**Issue**: API returns 500 errors about missing CSV files

**Solution**:
- Ensure `/data/` directory exists in project root
- Run `python pool.py observe` from project root to initialize CSV files
- Check file permissions

### Semantic Search Not Working

**Issue**: Embeddings endpoints fail or semantic search unavailable

**Solution**:
```bash
# Install dependencies
pip install chromadb sentence-transformers

# Initialize the index
curl -X POST http://localhost:8000/api/embeddings/initialize

# Rebuild index from CSV
curl -X POST http://localhost:8000/api/embeddings/rebuild
```

### Port Already in Use

**Issue**: "Address already in use" error

**Solution**:
```bash
# Find process using port 8000
lsof -ti:8000

# Kill it
kill -9 $(lsof -ti:8000)
```

### Vision Processing Fails

**Issue**: Image upload returns errors

**Solution**:
- Ensure Pillow and pillow-heif are installed
- Check supported formats (JPEG, PNG, HEIC, HEIF)
- Verify Ollama has vision model: `ollama pull llama3.2-vision`

## Usage Examples

### Basic Memory Operations

```bash
# Create a memory
curl -X POST http://localhost:8000/api/matter \
  -H "Content-Type: application/json" \
  -d '{
    "timestamp_actual": "2024-01-15",
    "raw": "Had a breakthrough conversation with Sarah about boundaries",
    "layers": "relational|self",
    "tags": "Sarah,boundaries,growth",
    "toxicity": 1,
    "nutrient_density": 4
  }'

# Search memories
curl "http://localhost:8000/api/matter?layer=relational&min_nutrient=4"

# Get pool stats
curl http://localhost:8000/api/pool/stats
```

### Chat with Memory Context

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "user", "content": "What patterns do I have around boundaries?"}
    ],
    "smart_context": true
  }'
```

### Smart Ingestion

```bash
# Step 1: Analyze
curl -X POST http://localhost:8000/api/ingest/analyze \
  -H "Content-Type: application/json" \
  -d '{"raw_text": "Talked to mom today about the family dynamics..."}'

# Step 2: Parse (with context)
curl -X POST http://localhost:8000/api/ingest/parse \
  -H "Content-Type: application/json" \
  -d '{
    "raw_text": "Talked to mom today...",
    "context_memory_ids": ["mm_001", "mm_002"]
  }'

# Step 3: Save
curl -X POST http://localhost:8000/api/ingest/save \
  -H "Content-Type: application/json" \
  -d '{"entries": [...]}'
```

### Bacteria Synthesis

```bash
# Discover opportunities
curl http://localhost:8000/api/bacteria/discover

# Auto-synthesize top 5 clusters
curl -X POST "http://localhost:8000/api/bacteria/synthesize-batch?limit=5"
```

### Oracle Analysis

```bash
# Analyze a pattern
curl -X POST http://localhost:8000/api/oracle/pattern \
  -H "Content-Type: application/json" \
  -d '{"pattern_tag": "pattern:avoidance"}'

# Investigate temporal gap
curl -X POST http://localhost:8000/api/oracle/temporal \
  -H "Content-Type: application/json" \
  -d '{"year": 2023, "month": 7}'

# Trace relationship arc
curl -X POST http://localhost:8000/api/oracle/entity \
  -H "Content-Type: application/json" \
  -d '{"person": "Sarah"}'
```

## Related Documentation

- **Main README**: `/README.md` - Full system overview and CLI usage
- **Frontend README**: `/frontend/README.md` - Frontend setup and features
- **POOL_STATES_GUIDE.md**: Pool state concepts and health metrics
- **SYNTHESIS_REDESIGN.md**: Synthesis system architecture
- **BACTERIA.md**: Autonomous synthesis discovery system

## Next Steps

After starting the API:

1. **Start Ollama** (for AI features):
   ```bash
   ollama serve
   ollama pull llama3.2
   ```

2. **Start the frontend**:
   ```bash
   cd ../frontend && npm run dev
   ```

3. **Open the interface**: http://localhost:5173

4. **Initialize the system**:
   - Configure your name and relationships in Settings
   - Import memory matter via Ingest or CSV upload
   - Try the Chat interface to explore your memories
   - Use Oracle modes for deep analysis

5. **Optional - Enable semantic search**:
   ```bash
   pip install chromadb sentence-transformers
   curl -X POST http://localhost:8000/api/embeddings/initialize
   ```

## API Documentation

Interactive API documentation is available at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

These provide:
- Complete endpoint reference
- Request/response schemas
- Interactive testing interface
- Example requests
