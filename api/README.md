# Synthesis Pool API

FastAPI backend that serves the Synthesis Pool data to the frontend interface.

## Overview

This API provides RESTful endpoints to:
- Read and write memory matter
- Create and manage synthesis outputs
- Query pool state and statistics
- Export data in CSV/JSON formats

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

- **FastAPI** - Modern web framework for building APIs
- **Uvicorn** - ASGI server for running FastAPI
- **Pandas** - CSV data manipulation
- **python-multipart** - File upload support

See `requirements.txt` for specific versions.

## Architecture

```
api/
├── main.py              # FastAPI app initialization, CORS config
├── requirements.txt     # API-specific dependencies
└── routes/
    ├── matter.py        # Memory matter endpoints
    ├── synthesis.py     # Synthesis output endpoints
    ├── pool.py          # Pool state and statistics
    └── export.py        # CSV/JSON export endpoints
```

The API imports core functionality from the project root:
- `models.py` - Data classes and validation
- `operations.py` - Core business logic
- `viz.py` - Visualization generation

## API Endpoints

### Health Check

```
GET /api/health
```

Returns API status.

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

## Common Issues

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

### Port Already in Use

**Issue**: "Address already in use" error

**Solution**:
```bash
# Find process using port 8000
lsof -ti:8000

# Kill it
kill -9 $(lsof -ti:8000)
```

## Related Documentation

- **Main README**: `/README.md` - Full system overview and CLI usage
- **Frontend README**: `/frontend/README.md` - Frontend setup
- **PATHWAYS.md**: `/.pool/PATHWAYS.md` - Operations reference
- **SYSTEM_MAP.md**: `/.pool/SYSTEM_MAP.md` - Full stack architecture

## Next Steps

After starting the API:
1. Start the frontend: `cd ../frontend && npm run dev`
2. Open http://localhost:5173
3. Import memory matter via the web interface
4. Query and visualize your data
