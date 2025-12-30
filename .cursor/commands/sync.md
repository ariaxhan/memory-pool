# sync — Align Frontend & Backend

Ensure frontend and backend are synchronized: schemas match, data flows correctly, integration points work.

## What This Does

Verifies and fixes alignment between frontend and backend layers.

## Usage

Run when:
- After backend schema changes
- After frontend type changes
- After API endpoint modifications
- Data seems stale or inconsistent
- Import/export not working
- Integration issues arise

## Sync Checklist

### 1. Data Schema Alignment

**Check:** Do CSV schemas match frontend types?

**Backend schema:** `models.py`
```python
class MemoryMatter(BaseModel):
    id: str
    timestamp_actual: date
    # ... other fields
```

**Frontend types:** `src/lib/stores/matter.ts`
```typescript
export interface MemoryMatter {
  id: string;
  timestamp_actual: string;  // ISO date string
  // ... other fields
}
```

**Verify:**
```bash
# Compare field names
grep "class MemoryMatter" api/models.py -A 20
grep "interface MemoryMatter" frontend/src/lib/stores/matter.ts -A 20

# Fields should match (accounting for Python snake_case vs TS camelCase)
```

**Fix if misaligned:**
1. Update backend model in `models.py`
2. Update frontend interface in stores
3. Update CSV if needed
4. Test import/export

### 2. API Contract Alignment

**Check:** Do API endpoints match frontend client?

**Backend endpoints:** `api/routes/*.py`
```python
@router.get("/api/matter")
async def get_matter(
    layer: Optional[str] = None,
    tag: Optional[str] = None,
    # ... other params
):
```

**Frontend client:** `src/lib/api/client.ts`
```typescript
export async function getMatter(params: {
  layer?: string;
  tag?: string;
  // ... other params
}) {
  const query = new URLSearchParams();
  // ... build query
  return fetch(`/api/matter?${query}`);
}
```

**Verify:**
```bash
# Test endpoint directly
curl 'http://localhost:8000/api/matter?layer=work&limit=1'

# Test through frontend proxy
curl 'http://localhost:5173/api/matter?layer=work&limit=1'

# Should return same data
```

**Fix if misaligned:**
1. Update API endpoint signature
2. Update frontend client function
3. Update any components using the endpoint
4. Test in browser

### 3. CSV Format Consistency

**Check:** Can backend read what frontend writes?

**Test import flow:**
```bash
# 1. Export from backend
curl http://localhost:8000/api/export/matter.csv -o test_export.csv

# 2. Try importing via frontend
# Go to http://localhost:5173/import
# Drop test_export.csv
# Should import without errors

# 3. Verify data
curl http://localhost:8000/api/matter?limit=1
```

**Common mismatches:**
- Date format (YYYY-MM-DD vs ISO)
- Boolean format (true/false vs 1/0)
- Null handling (empty string vs null)
- Array format (comma-separated vs JSON)

**Fix:**
- Update CSV parsing in `utils/csv.ts`
- Update CSV writing in backend routes
- Ensure consistent formatting

### 4. Proxy Configuration

**Check:** Is Vite proxy working?

**Config:** `frontend/vite.config.ts`
```typescript
export default defineConfig({
  plugins: [sveltekit()],
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, '/api')
      }
    }
  }
});
```

**Verify:**
```bash
# Backend directly
curl http://localhost:8000/api/health

# Through frontend proxy
curl http://localhost:5173/api/health

# Both should return same response
```

**Fix if broken:**
1. Check proxy config in vite.config.ts
2. Restart frontend dev server
3. Check CORS in api/main.py
4. Verify backend is running on port 8000

### 5. CORS Configuration

**Check:** Are CORS headers correct?

**Config:** `api/main.py`
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**Verify:**
```bash
# Check CORS headers
curl -I http://localhost:8000/api/health

# Should include:
# Access-Control-Allow-Origin: http://localhost:5173
```

**Fix if broken:**
1. Update CORS middleware in main.py
2. Restart backend
3. Hard refresh frontend (Cmd+Shift+R)

### 6. Data Flow Verification

**Test complete flow:**

**A. Feed → Backend → Frontend**
```bash
# 1. Add matter via backend
curl -X POST http://localhost:8000/api/matter \
  -H "Content-Type: application/json" \
  -d '{"id":"mm_test","timestamp_actual":"2024-12-29",...}'

# 2. Check it appears in frontend
# Open http://localhost:5173/matter
# Search for mm_test
# Should appear
```

**B. Frontend → Backend → CSV**
```bash
# 1. Import via frontend
# Go to http://localhost:5173/import
# Paste CSV data
# Click Import

# 2. Check CSV file
tail -1 data/memory_matter.csv
# Should show new entry

# 3. Check backend serves it
curl http://localhost:8000/api/matter?id=mm_test
```

**C. CSV → Backend → Frontend**
```bash
# 1. Manually edit CSV
echo 'mm_manual,2024-12-29,...' >> data/memory_matter.csv

# 2. Restart backend (to reload CSV)
# Kill and restart uvicorn

# 3. Check frontend
# Refresh http://localhost:5173/matter
# Should show mm_manual
```

## Sync Procedures

### After Schema Change

```bash
# 1. Update backend model
# Edit models.py

# 2. Update frontend type
# Edit src/lib/stores/*.ts

# 3. Update CSV header if needed
# Edit data/*.csv

# 4. Update MEMBRANE.md
# Document new schema

# 5. Restart both servers
cd api && python -m uvicorn main:app --reload --port 8000
cd frontend && npm run dev

# 6. Test import/export
# Use frontend import page
```

### After API Change

```bash
# 1. Update backend endpoint
# Edit api/routes/*.py

# 2. Update frontend client
# Edit src/lib/api/client.ts

# 3. Update components using endpoint
# Edit relevant components

# 4. Test endpoint
curl http://localhost:8000/api/new-endpoint

# 5. Test in browser
# Open frontend, use feature
```

### Full Resync

```bash
# Nuclear option - full realignment

# 1. Stop everything
# Kill all terminals

# 2. Backup data
cp -r data/ data_backup/

# 3. Clear caches
rm -rf frontend/.svelte-kit
rm -rf frontend/node_modules
rm -rf api/__pycache__

# 4. Reinstall
cd frontend && npm install
cd api && pip install -r requirements.txt

# 5. Restart
cd api && python -m uvicorn main:app --reload --port 8000
cd frontend && npm run dev

# 6. Test everything
# Run tend command
# Test each page
# Test import/export
```

## Validation

### Schema Validation
```bash
# Backend can parse CSV
python -c "from operations import ensure_data_files; import pandas as pd; print(len(pd.read_csv('data/memory_matter.csv')))"

# Frontend can parse CSV
# Use import page, should show no validation errors
```

### API Validation
```bash
# All endpoints respond
curl http://localhost:8000/api/health
curl http://localhost:8000/api/matter?limit=1
curl http://localhost:8000/api/synthesis?limit=1
curl http://localhost:8000/api/pool/state
curl http://localhost:8000/api/pool/stats
```

### Integration Validation
```bash
# Frontend can reach backend
# Open browser console
fetch('/api/health').then(r => r.json()).then(console.log)

# Should show: {"status": "healthy"}
```

## Common Sync Issues

**"Failed to fetch"**
- Backend not running
- Proxy misconfigured
- CORS issue
- Wrong port

**"Validation error"**
- Schema mismatch
- Type mismatch
- Missing required field
- Wrong format

**"Stale data"**
- Backend not reloaded
- Frontend cache
- CSV not saved
- Need hard refresh

**"Import fails"**
- CSV format wrong
- Schema mismatch
- Validation too strict
- Encoding issue

## Related Commands

- `tend` - Check system health
- `filter` - Fix sync issues
- `record` - Document sync state

