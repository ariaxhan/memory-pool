# SYSTEM_MAP — Full Stack Overview

## Architecture Layers

```
┌─────────────────────────────────────────────┐
│         Frontend (Svelte + TypeScript)       │
│         http://localhost:5173                │
│  ┌────────────────────────────────────────┐ │
│  │ Routes: /, /matter, /synthesize,       │ │
│  │         /visualize, /import            │ │
│  │                                        │ │
│  │ Components: pool/, matter/,            │ │
│  │            synthesis/, viz/, import/   │ │
│  │                                        │ │
│  │ Stores: matter, synthesis, pool        │ │
│  │                                        │ │
│  │ API Client: client.ts                  │ │
│  └────────────────────────────────────────┘ │
└─────────────────────────────────────────────┘
                     │
                     │ HTTP/JSON
                     │ Vite Proxy: /api → :8000
                     ▼
┌─────────────────────────────────────────────┐
│         Backend (FastAPI + Python)           │
│         http://localhost:8000                │
│  ┌────────────────────────────────────────┐ │
│  │ Routes:                                │ │
│  │  - /api/matter (CRUD + query)          │ │
│  │  - /api/synthesis (CRUD)               │ │
│  │  - /api/pool (state, stats, history)   │ │
│  │  - /api/export (CSV/JSON)              │ │
│  │                                        │ │
│  │ Models: Pydantic validation            │ │
│  │ Operations: feed, observe, harvest     │ │
│  └────────────────────────────────────────┘ │
└─────────────────────────────────────────────┘
                     │
                     │ Read/Write CSV
                     ▼
┌─────────────────────────────────────────────┐
│              Data Layer (CSV)                │
│              /data/                          │
│  ┌────────────────────────────────────────┐ │
│  │ memory_matter.csv                      │ │
│  │ synthesis_outputs.csv                  │ │
│  │ pool_states.csv                        │ │
│  └────────────────────────────────────────┘ │
└─────────────────────────────────────────────┘
```

## File Organization

```
memory-pool/
├── .pool/                      # Governance docs
│   ├── SUBSTRATE.md            # Architecture state
│   ├── MEMBRANE.md             # Data schemas
│   ├── PATHWAYS.md             # Operations reference
│   ├── SYSTEM_MAP.md           # This file
│   ├── CULTURE_LOG.md          # Development log
│   ├── CONTAMINATION_LOG.md    # Issues log
│   ├── POOL_MEMORY.md          # Decisions & context
│   └── WORKFLOWS.md            # Common workflows
│
├── .cursor/commands/           # Operational commands
│   ├── tend.md                 # System health check
│   ├── feed.md                 # Add memory matter
│   ├── culture.md              # Develop features
│   ├── filter.md               # Fix issues
│   ├── harvest.md              # Create synthesis
│   ├── surface.md              # Frontend ops
│   ├── sync.md                 # Align layers
│   └── record.md               # Document state
│
├── data/                       # The pool (CSV files)
│   ├── memory_matter.csv
│   ├── synthesis_outputs.csv
│   └── pool_states.csv
│
├── api/                        # Backend layer
│   ├── main.py                 # FastAPI app
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── matter.py           # Memory matter endpoints
│   │   ├── synthesis.py        # Synthesis endpoints
│   │   ├── pool.py             # Pool state endpoints
│   │   └── export.py           # Export endpoints
│   └── requirements.txt
│
├── frontend/                   # Frontend layer
│   ├── src/
│   │   ├── lib/
│   │   │   ├── components/
│   │   │   │   ├── pool/       # Dashboard components
│   │   │   │   ├── matter/     # Matter browsing
│   │   │   │   ├── synthesis/  # Synthesis creation
│   │   │   │   ├── viz/        # Visualizations
│   │   │   │   ├── import/     # CSV import
│   │   │   │   └── ui/         # Navigation
│   │   │   ├── stores/
│   │   │   │   ├── matter.ts
│   │   │   │   ├── synthesis.ts
│   │   │   │   └── pool.ts
│   │   │   ├── api/
│   │   │   │   └── client.ts   # API functions
│   │   │   └── utils/
│   │   │       ├── csv.ts      # CSV parsing
│   │   │       └── format.ts   # Formatters
│   │   ├── routes/
│   │   │   ├── +layout.svelte
│   │   │   ├── +page.svelte    # Dashboard
│   │   │   ├── matter/
│   │   │   ├── synthesize/
│   │   │   ├── visualize/
│   │   │   └── import/
│   │   └── app.css             # Design system
│   ├── package.json
│   └── vite.config.ts          # Proxy config
│
├── operations.py               # Core operations
├── models.py                   # Pydantic models
├── pool.py                     # CLI interface
├── viz.py                      # Plotly generation
│
├── START.md                    # Startup guide
├── QUICK_START.md              # Quick reference
└── README.md                   # Project overview
```

## Data Flow Diagrams

### Import Flow
```
User drops CSV
     ↓
DropZone.svelte parses with csv.ts
     ↓
CsvPreview.svelte shows preview
     ↓
ValidationErrors.svelte shows issues
     ↓
User clicks Import
     ↓
POST /api/matter/import
     ↓
Backend validates & appends to CSV
     ↓
Frontend refreshes matter store
     ↓
MatterList.svelte displays new entries
```

### Query Flow
```
User enters search/filters in FilterBar.svelte
     ↓
FilterBar emits filter change event
     ↓
matter/+page.svelte updates query params
     ↓
matter.ts store calls fetchMatter()
     ↓
GET /api/matter?layer=X&tag=Y&...
     ↓
Backend filters CSV data
     ↓
Returns JSON array
     ↓
Store updates matter array
     ↓
MatterList.svelte displays filtered results
```

### Synthesis Flow
```
User selects matter in MatterList.svelte
     ↓
Clicks "Synthesize" button
     ↓
Navigate to /synthesize
     ↓
Click "Harvest from N selected"
     ↓
HarvestModal.svelte opens
     ↓
User fills 3-step form
     ↓
POST /api/synthesis
     ↓
Backend appends to synthesis_outputs.csv
     ↓
Frontend refreshes synthesis store
     ↓
OutputCard.svelte displays new synthesis
```

### Visualization Flow
```
User navigates to /visualize
     ↓
Page loads matter & synthesis from stores
     ↓
Each viz component processes data:
  - Timeline: groups by week
  - Heatmap: groups by layer × month
  - Scatter: plots toxicity × nutrient
  - TagNetwork: calculates co-occurrence
  - SynthesisGraph: builds matter → synthesis links
     ↓
Plotly.newPlot() renders interactive charts
     ↓
User can expand, hover, interact
```

## Integration Points

### 1. API Proxy
**Location:** `frontend/vite.config.ts`
**Purpose:** Route `/api/*` requests to backend
**Configuration:**
```typescript
server: {
  proxy: {
    '/api': {
      target: 'http://localhost:8000',
      changeOrigin: true
    }
  }
}
```

### 2. CORS
**Location:** `api/main.py`
**Purpose:** Allow frontend to call backend
**Configuration:**
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)
```

### 3. CSV Schema
**Location:** `/data/*.csv`
**Purpose:** Shared data format
**Contract:** See MEMBRANE.md
**Validation:** 
- Backend: Pydantic models
- Frontend: csv.ts validation

### 4. API Contract
**Location:** `api/routes/*.py` + `frontend/src/lib/api/client.ts`
**Purpose:** Agreed endpoint signatures
**Format:** REST JSON
**Endpoints:** See PATHWAYS.md

## Dependencies

### Backend
- **fastapi** - Web framework
- **uvicorn** - ASGI server
- **pandas** - CSV operations
- **pydantic** - Data validation
- **plotly** - Visualization generation (optional)
- **python-dateutil** - Date parsing

### Frontend
- **@sveltejs/kit** - Framework
- **svelte** - UI library (v5)
- **typescript** - Type safety
- **vite** - Build tool
- **plotly.js-dist-min** - Interactive charts

## Port Assignments

- **8000** - Backend (FastAPI/uvicorn)
- **5173** - Frontend (Vite dev server)
- **5174** - Frontend preview (if using `npm run preview`)

## Environment

### Development
- Backend: `--reload` flag for hot reload
- Frontend: Vite HMR enabled
- Data: Direct CSV access
- Logs: Terminal output

### Production (Future)
- Backend: Deploy with gunicorn/uvicorn
- Frontend: Static build in `frontend/build/`
- Data: Consider database migration
- Logs: Structured logging

## Communication Patterns

### Frontend → Backend
- **Method:** HTTP requests via fetch()
- **Format:** JSON
- **Auth:** None (local development)
- **Error Handling:** Try/catch in stores

### Backend → Data
- **Method:** pandas read_csv() / to_csv()
- **Format:** CSV
- **Locking:** None (single-user assumption)
- **Validation:** Pydantic models

### User → Frontend
- **Method:** Browser interactions
- **State:** Svelte stores (reactive)
- **Persistence:** None (fetches on load)
- **Offline:** Not supported

## State Management

### Frontend State
**Location:** `frontend/src/lib/stores/`

**matter.ts:**
- `matter` - Array of all matter
- `matterLoading` - Loading state
- `matterError` - Error state
- `selectedMatterId` - Single selection
- `selectedMatterIds` - Multi-selection

**synthesis.ts:**
- `synthesis` - Array of all synthesis
- `synthesisLoading` - Loading state
- `synthesisError` - Error state

**pool.ts:**
- `poolState` - Current pool state
- `poolStats` - Aggregate statistics
- `poolLoading` - Loading state
- `poolError` - Error state

### Backend State
- **Stateless** - Each request reads from CSV
- **No caching** - Always fresh data
- **No sessions** - No user tracking

### Data State
- **Source of truth:** CSV files in `/data/`
- **Persistence:** File system
- **Backup:** Manual or git
- **Versioning:** Git commits

## Last Updated
2025-12-29 - Initial system map

