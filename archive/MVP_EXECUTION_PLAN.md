# Memory Pool MVP — Parallel Execution Plan

**Goal**: Deploy working frontend + backend to Cloudflare in 1-2 hours

**Philosophy**: Ship fast, iterate later. No encryption yet, just get the app live.

---

## MVP Scope

### IN SCOPE (Ship now)
- ✓ SvelteKit frontend (existing code, adapt for Cloudflare)
- ✓ Cloudflare Workers API (CRUD operations)
- ✓ D1 database (SQLite, store memories/syntheses)
- ✓ Basic authentication (simple password check, no encryption yet)
- ✓ Deploy to Pages + Workers

### OUT OF SCOPE (Later)
- ✗ Event-horizon encryption (add in Phase 2)
- ✗ WebLLM synthesis (add in Phase 2)
- ✗ Vector embeddings (add in Phase 2)
- ✗ Background workers (add in Phase 2)
- ✗ Complex UI features (3D view, etc.)

---

## Parallel Agent Plan (5 agents, no conflicts)

### AGENT-1: Frontend Adapter
**Duration**: 20 min
**Input**: `frontend/` (existing SvelteKit app)
**Output**: `frontend-cf/` (Cloudflare-ready)
**Tasks**:
1. Copy `frontend/` → `frontend-cf/`
2. Install `@sveltejs/adapter-cloudflare`
3. Update `svelte.config.js` to use Cloudflare adapter
4. Update `package.json` (add cloudflare deps)
5. Remove API calls to localhost:8000 (prep for Workers API)
6. Test build: `npm run build`

**Output file**: `frontend-cf/` directory

---

### AGENT-2: Workers API
**Duration**: 30 min
**Input**: Requirements (CRUD for memories/syntheses)
**Output**: `workers/` (Hono API + D1 bindings)
**Tasks**:
1. Create `workers/` directory
2. Init Cloudflare Workers project: `npm create cloudflare@latest`
3. Install Hono framework
4. Create routes:
   - `GET /api/memories` - list all
   - `POST /api/memories` - create
   - `GET /api/memories/:id` - get one
   - `PUT /api/memories/:id` - update
   - `DELETE /api/memories/:id` - delete
   - Same for `/api/syntheses`
5. Add D1 bindings in `wrangler.toml`
6. Add CORS middleware
7. Test locally: `npm run dev`

**Output file**: `workers/` directory

---

### AGENT-3: D1 Database Schema
**Duration**: 15 min
**Input**: Existing data models (`models.py`)
**Output**: `workers/schema.sql`
**Tasks**:
1. Convert Python models to SQL schema
2. Create tables:
   - `memory_matter` (id, timestamp, raw, layers, tags, toxicity, nutrient_density, etc.)
   - `synthesis_outputs` (id, type, derived_from, label, description, etc.)
   - `pool_states` (snapshot_date, health, matter_count, etc.)
3. Create indexes for common queries
4. Add migration script
5. Test schema creation: `wrangler d1 execute DB --file=schema.sql`

**Output file**: `workers/schema.sql`

---

### AGENT-4: Frontend-Workers Integration
**Duration**: 25 min
**Input**: `frontend-cf/` (Agent 1 output), `workers/` (Agent 2 output)
**Output**: Updated frontend with API calls
**Tasks**:
1. Create API client: `frontend-cf/src/lib/api.ts`
2. Update stores to use Workers API instead of localhost
3. Add environment variable for API URL
4. Update all components to handle async API calls
5. Add error handling and loading states
6. Test integration locally (Workers dev + Frontend dev)

**Output file**: `frontend-cf/src/lib/api.ts` + updated stores

---

### AGENT-5: Deployment Config
**Duration**: 20 min
**Input**: All agent outputs
**Output**: `wrangler.toml`, deployment docs
**Tasks**:
1. Create `wrangler.toml` for Workers
   - D1 binding
   - CORS settings
   - Environment vars
2. Create deployment script: `deploy.sh`
3. Create `DEPLOY.md` with instructions:
   - D1 database creation
   - Workers deployment
   - Pages deployment
   - Custom domain setup
4. Add `.env.example` for local development

**Output file**: `wrangler.toml`, `deploy.sh`, `DEPLOY.md`

---

## Agent Communication Contract

### Read-Only Zones (Safe to read from any agent)
- `/api/` (existing Python backend - for reference)
- `/frontend/` (existing frontend - for reference)
- `models.py`, `operations.py` (existing Python code)
- `docs/` (documentation)

### Write Zones (Each agent owns exclusively)
```
AGENT-1: frontend-cf/
AGENT-2: workers/src/
AGENT-3: workers/schema.sql
AGENT-4: frontend-cf/src/lib/api.ts, frontend-cf/src/lib/stores/
AGENT-5: wrangler.toml, deploy.sh, DEPLOY.md
```

### Coordination Points (Agents must agree on these)
- **API endpoints**: AGENT-2 defines, AGENT-4 consumes
- **Data types**: AGENT-3 defines SQL, AGENT-4 defines TypeScript interfaces
- **Environment vars**: AGENT-5 defines, others reference

### Synchronization
1. AGENT-2 and AGENT-3 can run immediately (independent)
2. AGENT-1 can run immediately (independent)
3. AGENT-4 waits for AGENT-1 and AGENT-2 to complete
4. AGENT-5 waits for all others to complete

---

## Execution Order

### Phase 1: Foundation (Parallel)
```
AGENT-1 ──┐
AGENT-2 ──┼─→ Foundation complete
AGENT-3 ──┘
```

### Phase 2: Integration (Sequential)
```
Foundation → AGENT-4 → Integration complete
```

### Phase 3: Deploy (Sequential)
```
Integration → AGENT-5 → Ready to deploy
```

---

## Tech Stack (Simplified for MVP)

| Layer | Technology | Why |
|-------|------------|-----|
| Frontend | SvelteKit + Svelte 5 | Existing codebase |
| Adapter | `@sveltejs/adapter-cloudflare` | Deploy to Pages |
| Backend | Cloudflare Workers + Hono | Fast, cheap, edge |
| Database | Cloudflare D1 (SQLite) | Free tier, easy |
| Auth | Simple password (no encryption yet) | MVP only |
| Deployment | `wrangler` CLI | Official Cloudflare tool |

---

## API Routes (For AGENT-2)

### Memories
```
GET    /api/memories              # List all (with filters)
POST   /api/memories              # Create
GET    /api/memories/:id          # Get one
PUT    /api/memories/:id          # Update
DELETE /api/memories/:id          # Delete
POST   /api/memories/search       # Search (text only for now)
```

### Syntheses
```
GET    /api/syntheses             # List all
POST   /api/syntheses             # Create
GET    /api/syntheses/:id         # Get one
DELETE /api/syntheses/:id         # Delete
```

### Pool
```
GET    /api/pool/status           # Get current pool state
```

### Health
```
GET    /api/health                # Health check
```

---

## Database Schema (For AGENT-3)

### memory_matter
```sql
CREATE TABLE memory_matter (
  id TEXT PRIMARY KEY,
  timestamp_actual DATE NOT NULL,
  timestamp_confidence TEXT DEFAULT 'exact',
  source_type TEXT DEFAULT 'journal',
  source_date DATE,
  raw TEXT NOT NULL,
  layers TEXT,
  tags TEXT,
  toxicity INTEGER DEFAULT 0,
  nutrient_density INTEGER DEFAULT 0,
  decay_state TEXT DEFAULT 'fresh',
  pool_reaction TEXT,
  linked_matter TEXT,
  name TEXT,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_memory_timestamp ON memory_matter(timestamp_actual);
CREATE INDEX idx_memory_tags ON memory_matter(tags);
CREATE INDEX idx_memory_toxicity ON memory_matter(toxicity);
CREATE INDEX idx_memory_nutrient ON memory_matter(nutrient_density);
```

### synthesis_outputs
```sql
CREATE TABLE synthesis_outputs (
  id TEXT PRIMARY KEY,
  type TEXT NOT NULL,
  derived_from TEXT NOT NULL,
  concentration INTEGER,
  label TEXT,
  description TEXT,
  application TEXT,
  harvest_date DATETIME DEFAULT CURRENT_TIMESTAMP,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_synthesis_type ON synthesis_outputs(type);
CREATE INDEX idx_synthesis_date ON synthesis_outputs(harvest_date);
```

### pool_states
```sql
CREATE TABLE pool_states (
  snapshot_date DATETIME PRIMARY KEY,
  health REAL,
  matter_count INTEGER,
  active_synthesis INTEGER,
  distress_signals INTEGER,
  contamination REAL
);
```

---

## Deployment Steps (For AGENT-5)

### 1. Create D1 Database
```bash
wrangler d1 create memory-pool-db
# Note the database_id
```

### 2. Apply Schema
```bash
wrangler d1 execute memory-pool-db --file=workers/schema.sql
```

### 3. Deploy Workers
```bash
cd workers
npm install
wrangler deploy
# Note the worker URL
```

### 4. Deploy Frontend
```bash
cd frontend-cf
npm install
npm run build
npx wrangler pages deploy .svelte-kit/cloudflare --project-name=memory-pool
```

### 5. Configure
- Set D1 binding in `wrangler.toml`
- Update frontend env with Worker URL
- Test end-to-end

---

## Success Criteria

- [ ] Frontend loads at `*.pages.dev`
- [ ] Can create a memory via UI
- [ ] Memory appears in list
- [ ] Can edit and delete memory
- [ ] Workers API responds at `/api/health`
- [ ] D1 database has data
- [ ] No errors in browser console
- [ ] No errors in Workers logs

---

## After MVP Ships

### Phase 2: Add Intelligence (Week 2)
- WebLLM integration (auto-naming, synthesis)
- Client-side embeddings (semantic search)
- Background synthesis (Web Workers)

### Phase 3: Add Security (Week 3)
- Event-horizon encryption (TypeScript port)
- Password → vault ID derivation
- Zero-knowledge architecture

### Phase 4: Polish (Week 4)
- 3D depth view
- Timeline visualization
- Export/import
- Voice memos

---

## Agent Instructions

### For Each Agent
1. Read this plan carefully
2. Review your input files/requirements
3. Work ONLY in your designated output directory
4. Write a brief report to `/tmp/agent-{N}-report.md` when done:
   - What you built
   - Where the files are
   - Any issues or decisions
   - What the next agent needs to know
5. Exit cleanly

### Communication
- Agents DO NOT modify each other's output directories
- Agents DO NOT run deployment commands (AGENT-5 only)
- Agents DO document their work for the next agent

---

## Ready to Execute?

Once confirmed, I'll:
1. Create `cloudflare-workers` branch
2. Create worktree
3. Spawn 5 parallel agents
4. Monitor progress
5. Integrate outputs
6. Test locally
7. Deploy to Cloudflare

**Estimated time: 1-2 hours end-to-end**
