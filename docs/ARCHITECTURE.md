# ● ARCHITECTURE | System Design

## Ψ Core Metaphor

```
Memory Matter → Pool Processing → Synthesis Outputs
     ↓              ↓                   ↓
  raw input    metabolization      distilled insight
```

- **Memory Matter**: Raw inputs (journals, memories, artifacts)
- **Pool**: Processing substrate that metabolizes inputs
- **Synthesis**: Outputs (medicine/material/fuel/toxin)
- **Pool States**: Health snapshots over time

## → Stack

| Layer | Tech |
|-------|------|
| Backend | FastAPI + Uvicorn (Python 3.11+) |
| Frontend | SvelteKit 2.49 + Svelte 5 (runes) + TypeScript |
| Data | CSV files (single source of truth) |
| Viz | Plotly.js |
| CLI | Click |

## → Data Flow

```
Π Input (CLI/Web)
    ↓
operations.py (core logic)
    ↓
models.py (validation)
    ↓
Δ data/*.csv (storage)
    ↓
api/routes/* (REST)
    ↓
frontend/stores/* (state)
    ↓
Ω Display
```

## → Directory Structure

```
/
├── api/                 # FastAPI backend
│   ├── main.py         # App init, CORS
│   └── routes/         # REST endpoints
├── frontend/           # SvelteKit app
│   ├── src/routes/     # Pages
│   ├── src/lib/
│   │   ├── components/ # UI components
│   │   ├── stores/     # State management
│   │   └── api/        # API client
├── data/               # CSV storage (gitignored)
├── docs/               # Documentation
├── .pool/              # Governance docs
├── .cursor/commands/   # AI coding commands
├── pool.py             # CLI tool
├── models.py           # Data classes
└── operations.py       # Business logic
```

## → Key Patterns

### CSV as Truth
- All state in `/data/*.csv`
- CLI + Web share same files
- No database dependency
- Human-readable, portable

### Frontend Architecture
- Svelte 5 runes: `$state`, `$derived`, `$props`
- Stores fetch from API, provide reactive state
- Dark void theme (see `app.css` tokens)
- All form elements styled with design system

### API Design
- REST endpoints under `/api/*`
- Pydantic validation
- pandas for CSV ops
- CORS configured for localhost dev

## → Design Tokens

```css
/* Backgrounds */
--void-0 to --void-5

/* Accents */
--glow-amber, --glow-coral, --glow-cyan, --glow-teal, --glow-violet

/* Text */
--text-primary, --text-secondary, --text-muted, --text-ghost

/* Spacing */
--space-1 to --space-16
```
