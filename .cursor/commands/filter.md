# filter — Remove Contamination

Identify and remove issues, bugs, or corrupted data from the system.

## What This Does

Helps diagnose and fix problems in backend, frontend, or data layer.

## Usage

When something is broken:
1. Identify the contamination
2. Locate the source
3. Remove with care
4. Stabilize affected areas
5. Record resolution in CONTAMINATION_LOG.md

## Common Contaminations

### 1. CSV Format Errors

**Symptoms:**
- API returns 500 error
- Import fails with parsing error
- Missing data in frontend

**Diagnosis:**
```bash
# Check CSV structure
head -5 data/memory_matter.csv

# Look for issues:
# - Unescaped quotes
# - Missing commas
# - Extra commas
# - Malformed rows
```

**Fix:**
```bash
# Open in text editor (not Excel!)
code data/memory_matter.csv

# Common fixes:
# - Wrap content with commas in quotes
# - Escape quotes: " becomes ""
# - Remove extra line breaks in content
# - Ensure all rows have same number of fields
```

**Verify:**
```bash
# Test CSV loads
python -c "import pandas as pd; print(len(pd.read_csv('data/memory_matter.csv')))"

# Check API
curl http://localhost:8000/api/matter?limit=1
```

### 2. Duplicate IDs

**Symptoms:**
- Unexpected behavior when selecting matter
- Wrong item displays in detail view

**Diagnosis:**
```bash
# Find duplicates
cut -d',' -f1 data/memory_matter.csv | sort | uniq -d
```

**Fix:**
```bash
# Open CSV
code data/memory_matter.csv

# Find duplicate ID
# Change one to next available number
# Save
```

### 3. Backend Crashes

**Symptoms:**
- API returns 500 errors
- Terminal shows Python traceback
- observe_pool() fails

**Diagnosis:**
```bash
# Check terminal output
# Look for error messages
# Check which endpoint fails

# Common issues:
# - Missing dependency
# - Invalid data in CSV
# - Path issues
```

**Fix:**
```bash
# For missing dependencies
cd api
pip install -r requirements.txt

# For data issues
# Fix the CSV causing problems

# For path issues
# Check operations.py DATA_DIR path
# Ensure it points to project_root/data/
```

### 4. Frontend Errors

**Symptoms:**
- White screen
- Console errors
- Components not rendering

**Diagnosis:**
```bash
# Check browser console (F12)
# Check terminal running `npm run dev`
# Look for TypeScript errors
```

**Fix:**
```bash
cd frontend

# For build errors
npm install

# For type errors
# Fix TypeScript issues in reported files

# For component errors
# Check component imports
# Verify props are correct
```

### 5. API Connection Issues

**Symptoms:**
- Frontend shows "Failed to fetch"
- Network errors in console
- CORS errors

**Diagnosis:**
```bash
# Check backend is running
curl http://localhost:8000/api/health

# Check frontend proxy
# Look at vite.config.ts

# Check CORS settings
# Look at api/main.py
```

**Fix:**
```bash
# Restart backend
cd api
python -m uvicorn main:app --reload --port 8000

# Restart frontend
cd frontend
npm run dev

# Verify proxy in vite.config.ts:
# server: {
#   proxy: {
#     '/api': {
#       target: 'http://localhost:8000',
#       changeOrigin: true
#     }
#   }
# }
```

### 6. Data Inconsistency

**Symptoms:**
- Matter count doesn't match
- Missing entries
- Stale data displayed

**Diagnosis:**
```bash
# Count actual rows
wc -l data/memory_matter.csv

# Check API count
curl http://localhost:8000/api/matter | python3 -c "import sys, json; print(len(json.load(sys.stdin)))"

# Check frontend
# Open browser, check /matter page
```

**Fix:**
```bash
# Hard refresh frontend
# Cmd+Shift+R (Mac) or Ctrl+Shift+R (Windows)

# Restart backend to reload CSV
# Kill uvicorn process
# Restart: python -m uvicorn main:app --reload --port 8000

# If data truly missing
# Restore from backup
cp ~/backups/memory_matter.csv data/
```

## Contamination Response Protocol

### Step 1: Identify
- What's broken?
- What error messages?
- When did it start?
- What changed recently?

### Step 2: Isolate
- Is it backend, frontend, or data?
- Can you reproduce it?
- Does it affect everything or just one feature?

### Step 3: Document
```markdown
# In .pool/CONTAMINATION_LOG.md

## [Date] - Issue: [Brief Description]
**Status:** Investigating
**Layer:** Backend/Frontend/Data
**Symptoms:** 
- Error message or behavior
**Started:** When noticed
**Recent Changes:** What was modified recently
```

### Step 4: Fix
- Apply appropriate fix from above
- Test thoroughly
- Verify no new issues introduced

### Step 5: Verify
```bash
# Run tend command
# Check all pages work
# Test the specific feature that was broken
# Verify data integrity
```

### Step 6: Record Resolution
```markdown
## [Date] - Issue: [Brief Description]
**Status:** Resolved ✅
**Root Cause:** What caused it
**Fix Applied:** What was done
**Prevention:** How to avoid in future
```

## Prevention Strategies

### For CSV Errors
- Always use proper CSV formatting
- Test imports with small batches first
- Keep backups before bulk changes
- Use frontend import (validates automatically)

### For Code Errors
- Test changes before committing
- Run `tend` after modifications
- Keep dependencies updated
- Follow TypeScript types strictly

### For Data Loss
- Regular backups (daily/weekly)
- Git commit data directory
- Export before major changes
- Test with copies, not originals

## Emergency Procedures

### Complete System Failure
```bash
# 1. Stop everything
# Kill all terminals

# 2. Restore from backup
cp ~/backups/data/* data/

# 3. Fresh start
cd api
python -m uvicorn main:app --reload --port 8000

cd frontend
npm run dev

# 4. Test
curl http://localhost:8000/api/health
open http://localhost:5173
```

### Data Corruption
```bash
# 1. Stop backend (don't write more bad data)

# 2. Backup current state (even if corrupted)
cp data/memory_matter.csv data/memory_matter.CORRUPTED.csv

# 3. Restore from last known good
cp ~/backups/memory_matter.csv data/

# 4. Restart and verify
```

## Related Commands

- `tend` - Check system health
- `sync` - Realign frontend/backend
- `record` - Document the issue and fix

