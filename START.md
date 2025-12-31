# Synthesis Pool - Quick Reference

Fast reference for starting up the system.

## Starting the System

### CLI Only

```bash
# Activate venv
source venv/bin/activate

# Use CLI commands
python pool.py observe
python pool.py feed --help
python pool.py query --help
```

### Web App (Frontend + API)

```bash
# Terminal 1: Start API
cd api
python -m uvicorn main:app --reload --port 8000

# Terminal 2: Start Frontend
cd frontend
npm run dev
```

Then open: **http://localhost:5173**

## URLs

- **Frontend**: http://localhost:5173
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## Routes

| Route | Description |
|-------|-------------|
| `/` | Dashboard (Pool state, health, distress signals) |
| `/matter` | Browse and filter memory matter |
| `/synthesize` | Create synthesis outputs |
| `/visualize` | Interactive charts |
| `/import` | CSV import |

## Data Location

All CSV files are in `/data/`:

- `memory_matter.csv` - All memories
- `synthesis_outputs.csv` - All synthesis outputs
- `pool_states.csv` - Pool health history

## Common Commands

### CLI

```bash
# Feed memory
python pool.py feed --date 2024-12-29 --source journal \
  --raw "Memory here" --layers work|self --tags tag1,tag2 \
  --toxicity 3 --nutrient 4

# Query
python pool.py query --layer work --after 2024-01-01

# Harvest
python pool.py harvest --type medicine --from mm_001,mm_002 \
  --concentration 4 --label "Insight" \
  --description "What it is" --application "What it's for"

# Visualize
python pool.py viz all
```

### API

```bash
# Health check
curl http://localhost:8000/api/health

# List matter
curl http://localhost:8000/api/matter

# Export CSV
curl http://localhost:8000/api/export/matter.csv -o data.csv
```

## Detailed Documentation

- **README.md** - Full system overview
- **api/README.md** - API setup and endpoints
- **frontend/README.md** - Frontend architecture and development
- **.pool/** - Governance docs (PATHWAYS, WORKFLOWS, etc.)
- **seeds/** - Seed files for memory extraction and interface design

## Troubleshooting

**API won't start**

- Check if port 8000 is in use: `lsof -ti:8000`
- Kill process: `kill -9 $(lsof -ti:8000)`

**Frontend won't start**

- Check if port 5173 is in use
- Clear cache: `rm -rf frontend/.svelte-kit && cd frontend && npm run dev`

**CORS errors**

- Verify API is running on port 8000
- Verify frontend is running on port 5173
- Check CORS settings in `api/main.py`

**CSV not found**

- Initialize: `python pool.py observe`
- Check `/data/` directory exists
