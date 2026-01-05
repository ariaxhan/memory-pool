# Synthesis Pool Governance

## Quick Access

### 📚 Documentation
All governance docs are in `.pool/` directory:

- **[PATHWAYS.md](.pool/PATHWAYS.md)** - Operations reference
- **[WORKFLOWS.md](.pool/WORKFLOWS.md)** - Common workflows
- **[SUBSTRATE.md](.pool/SUBSTRATE.md)** - Architecture state
- **[MEMBRANE.md](.pool/MEMBRANE.md)** - Data schemas
- **[SYSTEM_MAP.md](.pool/SYSTEM_MAP.md)** - Full stack overview
- **[CULTURE_LOG.md](.pool/CULTURE_LOG.md)** - Development log
- **[CONTAMINATION_LOG.md](.pool/CONTAMINATION_LOG.md)** - Issues log
- **[POOL_MEMORY.md](.pool/POOL_MEMORY.md)** - Decisions & context

### 🛠️ Commands
All operational commands are in `.cursor/commands/` directory:

- **[tend.md](.cursor/commands/tend.md)** - System health check
- **[feed.md](.cursor/commands/feed.md)** - Add memory matter
- **[culture.md](.cursor/commands/culture.md)** - Develop features
- **[filter.md](.cursor/commands/filter.md)** - Fix issues
- **[harvest.md](.cursor/commands/harvest.md)** - Create synthesis
- **[surface.md](.cursor/commands/surface.md)** - Frontend operations
- **[sync.md](.cursor/commands/sync.md)** - Align frontend/backend
- **[record.md](.cursor/commands/record.md)** - Document state

## Quick Start

### First Time Setup
```bash
# 1. Install dependencies
cd api
pip install -r requirements.txt

cd ../frontend
npm install

# 2. Start servers
cd ../api
python -m uvicorn main:app --reload --port 8000 &

cd ../frontend
npm run dev &

# 3. Open browser
open http://localhost:5173
```

### Daily Use
```bash
# Start both servers
cd api && python -m uvicorn main:app --reload --port 8000 &
cd frontend && npm run dev &

# Open app
open http://localhost:5173
```

## Common Tasks

### Add Memory Matter
1. Go to http://localhost:5173/import
2. Drop CSV file or paste content
3. Review preview
4. Click "Import"

See: [feed.md](.cursor/commands/feed.md)

### Create Synthesis
1. Go to http://localhost:5173/matter
2. Select related entries
3. Click "Synthesize"
4. Follow 3-step modal
5. Click "Harvest"

See: [harvest.md](.cursor/commands/harvest.md)

### Browse & Filter
1. Go to http://localhost:5173/matter
2. Use search bar for fulltext
3. Use filters for layers, tags, dates
4. Click entries for details

See: [PATHWAYS.md](.pool/PATHWAYS.md)

### View Visualizations
1. Go to http://localhost:5173/visualize
2. View 5 interactive charts
3. Click expand for fullscreen
4. Hover for details

See: [PATHWAYS.md](.pool/PATHWAYS.md)

### Check System Health
```bash
# Backend
curl http://localhost:8000/api/health

# Frontend
open http://localhost:5173

# Data
ls -lh data/
```

See: [tend.md](.cursor/commands/tend.md)

### Backup Data
```bash
# Quick backup
cp data/*.csv ~/backups/

# Or export via API
curl http://localhost:8000/api/export/matter.csv -o backup.csv
```

See: [WORKFLOWS.md](.pool/WORKFLOWS.md)

## Troubleshooting

### Data not showing
- Check backend is running: `curl http://localhost:8000/api/health`
- Check data directory: `ls -lh data/`
- Restart backend
- Hard refresh frontend (Cmd+Shift+R)

### Import fails
- Check CSV format matches schema (see [MEMBRANE.md](.pool/MEMBRANE.md))
- Look at validation errors in preview
- Fix errors and retry

### Server won't start
- Check port not in use: `lsof -i :8000` or `lsof -i :5173`
- Kill existing process: `kill -9 $(lsof -t -i:8000)`
- Check for errors in terminal

See: [filter.md](.cursor/commands/filter.md)

## Development

### Add New Feature
1. Document in [CULTURE_LOG.md](.pool/CULTURE_LOG.md)
2. Implement (see [culture.md](.cursor/commands/culture.md))
3. Test thoroughly
4. Update relevant docs
5. Record completion

### Fix Bug
1. Document in [CONTAMINATION_LOG.md](.pool/CONTAMINATION_LOG.md)
2. Identify root cause
3. Apply fix (see [filter.md](.cursor/commands/filter.md))
4. Test fix
5. Record resolution

### Make Decision
1. Document in [POOL_MEMORY.md](.pool/POOL_MEMORY.md)
2. Include context and rationale
3. Note implications

See: [record.md](.cursor/commands/record.md)

## Architecture

```
Frontend (Svelte 5)     Backend (FastAPI)      Data (CSV)
http://localhost:5173   http://localhost:8000  /data/
        │                       │                   │
        │      HTTP/JSON        │    Read/Write     │
        └──────────────────────>└──────────────────>│
                /api/*          pandas operations    │
                                                      │
                                    memory_matter.csv
                                    synthesis_outputs.csv
                                    pool_states.csv
```

See: [SYSTEM_MAP.md](.pool/SYSTEM_MAP.md)

## Philosophy

**CSV-Native:** All data in CSV format for longevity and portability

**Local-First:** Runs on localhost, no cloud dependencies

**Privacy-Focused:** No tracking, no external services

**Living Documentation:** Docs evolve with the system

**Personal Archaeology:** Memory matter as tangible, explorable data

See: [POOL_MEMORY.md](.pool/POOL_MEMORY.md)

## Current State (2025-12-29)

✅ **Complete:**
- Full frontend implementation (7 phases)
- All CRUD operations
- CSV import/export
- 5 interactive visualizations
- Filtering and search
- Synthesis creation flow
- Complete governance system
- 8 operational commands

⚠️ **Known Issues:**
- `observe_pool()` pandas crash (dashboard affected)
- All other functionality works perfectly

📊 **Data:**
- 64 memory matter entries
- 0 synthesis outputs (ready to create)
- Single data directory at `/data/`

See: [SUBSTRATE.md](.pool/SUBSTRATE.md) and [CULTURE_LOG.md](.pool/CULTURE_LOG.md)

## Next Steps

1. Fix `observe_pool()` pandas issue
2. Create first synthesis outputs
3. Test with more data
4. Regular backups
5. Enjoy exploring your memory pool! 🌊✨

---

**For full documentation, see [.pool/README.md](.pool/README.md)**







