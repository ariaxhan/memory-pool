# Synthesis Pool - Startup Guide

## Quick Start

### 1. Start the Backend (FastAPI)

```bash
# From the project root
cd api
python -m uvicorn main:app --reload --port 8000
```

The API will be available at: `http://localhost:8000`

### 2. Start the Frontend (SvelteKit)

```bash
# From the project root (in a new terminal)
cd frontend
npm run dev
```

The frontend will be available at: `http://localhost:5173`

## What's Implemented

✅ **Phase 1: SUBSTRATE - Foundation**
- SvelteKit project with TypeScript
- FastAPI backend with CORS
- Vite proxy to backend
- Complete design system (Bioluminescent Void aesthetic)
- Layout shell with navigation
- Breathing background animations

✅ **Phase 2: MEMBRANE - Data Flow**
- All FastAPI endpoints (matter, synthesis, pool, export)
- Svelte stores for state management
- API client with error handling
- CSV import/export functionality
- Loading states with sonar animations

✅ **Phase 3: PATHWAYS - Navigation**
- Complete filtering system (layers, tags, toxicity, nutrient, dates)
- Sorting controls
- Fulltext search with debouncing
- Multi-select with bulk operations
- Matter detail view with inline editing

✅ **Phase 4: SYNTHESIS - Creation**
- Multi-step harvest modal
- Type selection (medicine/material/fuel/toxin/unknown)
- Concentration slider
- Synthesis browse and filter
- Bloom animation on success

✅ **Phase 5: OBSERVATION - Dashboard**
- Health orb with animated states
- Pool statistics
- Distress signals display
- Recent activity feed
- Contamination warnings

✅ **Phase 6: VISUALIZATION - Charts**
- Timeline density histogram
- Layer heatmap
- Toxicity vs nutrient scatter
- Tag network graph
- Synthesis flow diagram
- All charts expandable to fullscreen

✅ **Phase 7: POLISH - Delight**
- Breathing background animation
- Ripple effects on import
- Pulse animations for high toxicity
- Glow effects for high nutrient
- Bloom animation on synthesis
- Sonar ping loading states
- Smooth transitions throughout

## API Endpoints

```
GET    /api/health                  # Health check
GET    /api/matter                  # List memory matter (with filters)
POST   /api/matter                  # Create single matter
POST   /api/matter/import           # Bulk import from CSV
GET    /api/matter/{id}             # Get single matter
PUT    /api/matter/{id}             # Update matter
DELETE /api/matter/{id}             # Delete matter
GET    /api/synthesis               # List synthesis outputs
POST   /api/synthesis               # Create synthesis
GET    /api/synthesis/{id}          # Get single synthesis
DELETE /api/synthesis/{id}          # Delete synthesis
GET    /api/pool/state              # Current pool state
GET    /api/pool/history            # Pool state history
GET    /api/pool/stats              # Aggregate statistics
GET    /api/export/matter.csv       # Export matter as CSV
GET    /api/export/matter.json      # Export matter as JSON
GET    /api/export/synthesis.csv    # Export synthesis as CSV
GET    /api/export/synthesis.json   # Export synthesis as JSON
```

## Routes

- `/` - Observe (Pool state dashboard)
- `/matter` - Browse and filter memory matter
- `/synthesize` - View and create synthesis outputs
- `/visualize` - All data visualizations
- `/import` - CSV import interface

## Design System

The interface uses the "Bioluminescent Void" aesthetic:
- **Deep water colors**: Dark blues and blacks
- **Bioluminescent accents**: Cyan, teal, amber, coral, violet
- **Slow motion**: Everything breathes and pulses like deep sea life
- **Organic warnings**: Coral and amber instead of harsh reds
- **Warm bone text**: Soft whites, not pure white

## Data Files

All data is stored in CSV files in the `/data` directory:
- `memory_matter.csv` - All memory matter entries
- `synthesis_outputs.csv` - All synthesis outputs
- `pool_states.csv` - Pool state history

## Next Steps

1. Import some memory matter via the Import page
2. Browse and filter your matter
3. Select multiple entries and create a synthesis
4. View visualizations to see patterns
5. Observe the pool state on the dashboard

Enjoy exploring the depths! 🌊

