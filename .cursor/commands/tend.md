# tend — System Health Check

Assess the health of the entire Synthesis Pool system: backend, frontend, and data integrity.

## What This Does

Checks all critical components and reports system health status.

## Usage

```bash
# In Cursor, use this as a command
# Or run manually:
cd /path/to/memory-pool
```

## Checklist

### Backend Health
- [ ] Backend server running on port 8000
- [ ] `/api/health` endpoint responds
- [ ] `/api/matter` returns data
- [ ] `/api/pool/state` responds
- [ ] No Python errors in terminal

### Frontend Health
- [ ] Frontend server running on port 5173
- [ ] Home page loads without errors
- [ ] Navigation works
- [ ] API proxy working (check browser console)
- [ ] No TypeScript errors

### Data Integrity
- [ ] `/data/memory_matter.csv` exists and is valid
- [ ] `/data/synthesis_outputs.csv` exists
- [ ] `/data/pool_states.csv` exists
- [ ] CSV files have headers
- [ ] No duplicate IDs
- [ ] All required fields present

### Integration Points
- [ ] Frontend can fetch matter from API
- [ ] Import flow works (test with small CSV)
- [ ] Export downloads work
- [ ] Visualizations render

## Expected Output

**Healthy System:**
```
✅ Backend: Running (http://localhost:8000)
✅ Frontend: Running (http://localhost:5173)
✅ Data: 64 matter entries, 0 synthesis outputs
✅ Integration: API proxy working
✅ Pool State: Can be calculated

Status: THRIVING
```

**Issues Detected:**
```
✅ Backend: Running
✅ Frontend: Running
⚠️  Data: memory_matter.csv has formatting errors on row 23
❌ Pool State: observe_pool() crashes (pandas issue)

Status: STRESSED
Action: Check row 23 in CSV, restart backend
```

## Quick Fixes

### Backend Not Running
```bash
cd api
python -m uvicorn main:app --reload --port 8000
```

### Frontend Not Running
```bash
cd frontend
npm run dev
```

### Data Directory Missing
```bash
mkdir -p data
# Restore from backup or initialize empty
```

### CSV Formatting Issues
- Open CSV in text editor
- Check for unescaped quotes
- Ensure all commas in content are within quotes
- Verify header row matches schema

### API Connection Issues
- Check vite.config.ts has proxy configured
- Verify CORS settings in api/main.py
- Check browser console for errors
- Restart both servers

## When to Run

- **Daily:** Before starting work
- **After changes:** After modifying backend or frontend
- **Before commits:** Ensure system is stable
- **After imports:** Verify data integrity
- **When issues arise:** First diagnostic step

## Related Commands

- `feed` - Add memory matter
- `filter` - Remove contamination
- `sync` - Align frontend/backend

