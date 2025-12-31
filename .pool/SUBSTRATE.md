# SUBSTRATE — Codebase State

## Current Architecture

### Backend (Python/FastAPI)
**Location:** `/api/`

**Core Files:**
- `main.py` - FastAPI application entry point with CORS
- `routes/matter.py` - Memory matter CRUD + query endpoints
- `routes/synthesis.py` - Synthesis output endpoints
- `routes/pool.py` - Pool state observation endpoints
- `routes/export.py` - CSV/JSON export endpoints

**Root Level:**
- `operations.py` - Core operations (feed, observe, harvest, query)
- `models.py` - Pydantic models for all data structures
- `pool.py` - Original CLI interface
- `viz.py` - Plotly visualization generation

**Dependencies:**
- FastAPI + uvicorn (API server)
- pandas (CSV operations)
- pydantic (data validation)
- plotly (visualization generation)

### Frontend (Svelte 5 + TypeScript)
**Location:** `/frontend/`

**Structure:**
```
src/
├── lib/
│   ├── components/
│   │   ├── pool/         # HealthOrb, DistressSignals, PoolStats, RecentActivity
│   │   ├── matter/       # MatterList, MatterCard, MatterDetail, FilterBar
│   │   ├── synthesis/    # HarvestModal, OutputCard
│   │   ├── viz/          # Timeline, Heatmap, Scatter, TagNetwork, SynthesisGraph
│   │   ├── import/       # DropZone, CsvPreview, ValidationErrors
│   │   └── ui/           # Nav
│   ├── stores/
│   │   ├── matter.ts     # Memory matter state management
│   │   ├── synthesis.ts  # Synthesis outputs state
│   │   └── pool.ts       # Pool state/health
│   ├── api/
│   │   └── client.ts     # FastAPI client functions
│   └── utils/
│       ├── csv.ts        # CSV parsing/validation
│       └── format.ts     # Date/layer/tag formatters
├── routes/
│   ├── +layout.svelte    # Shell with navigation
│   ├── +page.svelte      # Pool overview (observe)
│   ├── matter/+page.svelte
│   ├── synthesize/+page.svelte
│   ├── visualize/+page.svelte
│   └── import/+page.svelte
└── app.css               # Bioluminescent Void design system
```

**Dependencies:**
- SvelteKit (framework)
- TypeScript (type safety)
- Vite (build tool)
- plotly.js-dist-min (visualizations)

### Data Layer
**Location:** `/data/`

**CSV Files:**
- `memory_matter.csv` - All memory matter entries
- `synthesis_outputs.csv` - All synthesis outputs
- `pool_states.csv` - Pool state history

**Schema:** See MEMBRANE.md

### Integration Points

1. **API → Frontend**
   - Vite proxy: `/api/*` → `http://localhost:8000/api/*`
   - All communication via REST endpoints
   - JSON responses

2. **Data Flow**
   - Backend reads/writes CSV files in `/data/`
   - Frontend fetches via API
   - Import flow: Frontend → API → CSV

3. **Visualization**
   - Backend: `viz.py` generates static Plotly charts
   - Frontend: Plotly.js renders interactive charts from data

## Health Status

✅ **Stable:**
- All API endpoints functional
- Frontend fully built and running
- CSV import/export working
- Visualizations rendering
- Design system complete

⚠️ **Known Issues:**
- `observe_pool()` crashes on pool state calculation (pandas/numpy issue)
- Dashboard health orb affected
- All other functionality works

## Running State

**Backend:** Port 8000
```bash
cd api
python -m uvicorn main:app --reload --port 8000
```

**Frontend:** Port 5173
```bash
cd frontend
npm run dev
```

## Last Updated
2025-12-29 - Full frontend implementation complete




