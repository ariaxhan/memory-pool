# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**Synthesis Pool** is a personal data archaeology system that treats memories and life experiences as "memory matter" that can be processed, synthesized, and analyzed. It combines a CLI tool, FastAPI backend, and SvelteKit frontend, all sharing a single CSV-based data store.

### Core Metaphor
- **Memory Matter**: Raw inputs (journal entries, recalled memories, artifacts)
- **Pool**: Processing substrate that metabolizes inputs
- **Synthesis Outputs**: Distilled insights, patterns, and resolutions (medicine/material/fuel/toxin)
- **Pool States**: Health snapshots tracking system condition over time

## Development Commands

### Starting the System

```bash
# Backend (Terminal 1)
cd api
python -m uvicorn main:app --reload --port 8000

# Frontend (Terminal 2)
cd frontend
npm run dev

# Access: http://localhost:5173
# API Docs: http://localhost:8000/docs
```

### Installing Dependencies

```bash
# Python/CLI dependencies
pip install -r requirements.txt

# Backend dependencies
cd api
pip install -r requirements.txt

# Frontend dependencies
cd frontend
npm install
```

### CLI Tool Usage

```bash
# Feed memory matter
python pool.py feed --date 2024-12-15 --source journal \
  --raw "Memory content" --layers work|self \
  --tags tag1,tag2 --toxicity 3 --nutrient 4

# Observe pool state
python pool.py observe

# Query memories
python pool.py query --layer work --after 2024-01-01

# Harvest synthesis
python pool.py harvest --type medicine \
  --from mm_001,mm_002 --concentration 4 \
  --label "Insight Name" --description "Description" \
  --application "Application"

# Generate visualizations
python pool.py viz all
```

### Testing & Type Checking

```bash
# Frontend type checking
cd frontend
npm run check

# Run tests (if any exist)
python -m pytest
```

## Architecture

### Stack
- **Backend**: FastAPI + Uvicorn (Python 3.11+)
- **Frontend**: SvelteKit 2.49 + TypeScript 5.9 + Vite 7.2
- **Visualization**: Plotly.js (interactive charts)
- **Data**: CSV files in `/data/` (single source of truth)
- **CLI**: Click (Python CLI framework)

### Data Flow

```
User Input (CLI/Web)
    ↓
Core Operations (operations.py)
    ↓
Data Models (models.py with validation)
    ↓
CSV Storage (/data/)
    ↓
API Layer (FastAPI routes)
    ↓
Frontend (Svelte stores + components)
    ↓
Visualization & Display
```

### Directory Structure

- `/data/` - CSV files (memory_matter.csv, synthesis_outputs.csv, pool_states.csv)
- `/api/` - FastAPI backend
  - `main.py` - App initialization, CORS config
  - `routes/` - REST endpoints (matter.py, synthesis.py, pool.py, export.py)
- `/frontend/` - SvelteKit frontend
  - `src/routes/` - Pages (/, /matter, /synthesize, /visualize, /import)
  - `src/lib/components/` - UI components organized by feature
  - `src/lib/stores/` - State management (matter, synthesis, pool)
  - `src/lib/api/client.ts` - Typed API client wrapper
- `/pool.py` - CLI main tool
- `/models.py` - Data classes & validation
- `/operations.py` - Core business logic
- `/viz.py` - Visualization generators
- `/.pool/` - Governance documentation (see below)
- `/.cursor/commands/` - Operational commands for AI assistance

## Data Schema

### Memory Matter (memory_matter.csv)
- **id**: mm_NNN (unique identifier)
- **timestamp_actual**: YYYY-MM-DD (when memory occurred)
- **timestamp_confidence**: exact|month|quarter|fuzzy
- **source_type**: journal|recall|artifact|external
- **source_date**: YYYY-MM-DD (when fed to pool)
- **raw**: The actual memory content
- **layers**: Pipe-separated (work|self|relational|environmental|financial)
- **tags**: Comma-separated freeform tags
- **toxicity**: 0-5 (pain level)
- **nutrient_density**: 0-5 (insight value)
- **decay_state**: fresh|composting|inert
- **pool_reaction**: Optional pool interpretation
- **linked_matter**: Optional related matter IDs

### Synthesis Outputs (synthesis_outputs.csv)
- **id**: so_NNN
- **type**: medicine|material|fuel|toxin|unknown
- **derived_from**: Source memory_matter IDs
- **concentration**: 1-5 (potency)
- **label**: Short name
- **description**: What it is
- **application**: What it's for
- **harvest_date**: YYYY-MM-DD

### Pool States (pool_states.csv)
- **snapshot_date**: YYYY-MM-DD
- **health**: thriving|stressed|traumatized|dissociated
- **matter_count**: Total entries
- **active_synthesis**: Current processing
- **distress_signals**: Detected issues
- **contamination**: Problems

## Key Implementation Details

### CSV as Single Source of Truth
- All data lives in `/data/*.csv`
- Both CLI and web app read/write the same files
- No database - CSV-native approach for longevity and portability
- Backend uses pandas for CSV operations
- Frontend validates CSV format before import

### API Proxy Configuration
Frontend proxies `/api/*` to `http://localhost:8000` via Vite config. The backend handles CORS for development.

### State Management
Frontend uses Svelte stores (`matter.ts`, `synthesis.ts`, `pool.ts`) that fetch from API and provide reactive state to components.

### Validation Layers
- **Frontend**: CSV parsing and validation in `csv.ts` with user-facing error messages
- **Backend**: Pydantic models in API routes enforce types and enums
- **Models**: Python dataclasses in `models.py` with validation logic

### Known Issues
- `observe_pool()` has a pandas compatibility issue that affects the dashboard
- All other functionality works correctly

## Governance System

The `.pool/` directory contains living documentation:

- **SUBSTRATE.md** - Current architecture state
- **MEMBRANE.md** - Data schemas & field contracts
- **PATHWAYS.md** - Operations reference guide
- **WORKFLOWS.md** - Common operational workflows
- **SYSTEM_MAP.md** - Full stack architecture & diagrams
- **CULTURE_LOG.md** - Development activity log
- **CONTAMINATION_LOG.md** - Issue tracking & resolutions
- **POOL_MEMORY.md** - Architectural decisions & context

When making significant changes:
1. Document in relevant `.pool/` file
2. Update `CULTURE_LOG.md` with feature progress
3. Log issues in `CONTAMINATION_LOG.md`
4. Record architectural decisions in `POOL_MEMORY.md`

## Cursor Commands

The `.cursor/commands/` directory contains operational commands:
- **tend.md** - System health check
- **feed.md** - Add memory matter
- **culture.md** - Develop features
- **filter.md** - Fix issues
- **harvest.md** - Create synthesis
- **surface.md** - Frontend operations
- **sync.md** - Align frontend/backend
- **record.md** - Document state

These commands reference the governance docs for context.

## Common Development Tasks

### Adding a New API Endpoint
1. Add route in `api/routes/*.py`
2. Define Pydantic models if needed
3. Implement logic using `operations.py`
4. Test with curl or Swagger UI at `/docs`
5. Update frontend API client if needed

### Adding a New Frontend Component
1. Create component in `src/lib/components/[feature]/`
2. Import and use in appropriate route
3. Connect to stores for reactive data
4. Test in browser with `npm run dev`

### Adding a CSV Field
1. Update schema in `.pool/MEMBRANE.md`
2. Add column to CSV files in `/data/`
3. Update `models.py` dataclass
4. Update frontend TypeScript interface
5. Update validation in `csv.ts`
6. Update display components

### Adding a Visualization
1. Create component in `src/lib/components/viz/`
2. Use Plotly.js for interactive charts
3. Process data from stores
4. Add to `/visualize` route
5. Test with real data

### Debugging Data Issues
1. Check CSV files in `/data/` for formatting errors
2. Verify headers match schema in MEMBRANE.md
3. Look for unescaped quotes or improper comma handling
4. Use frontend import preview to catch validation errors
5. Check backend logs for pandas errors

## Philosophy & Principles

- **CSV-Native**: Simple, portable, human-readable format for longevity
- **Metaphor-Driven**: Evocative language (feed, harvest, toxicity) makes data processing intuitive
- **Local-First**: Runs on localhost, no cloud dependencies
- **Privacy-Focused**: No tracking, no external services
- **Living Documentation**: Governance docs evolve with the system
- **Dual Interface**: CLI for power users, web app for visual interaction

## Current State (Dec 2025)

- Full frontend implementation complete (7 phases)
- All CRUD operations working
- CSV import/export functional
- 5 interactive visualizations implemented
- Filtering and search operational
- Synthesis creation flow complete
- 64 memory matter entries in data
- Single known issue: `observe_pool()` pandas crash
