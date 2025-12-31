# CONTAMINATION_LOG — Issues & Resolutions

## Active Issues

### 2025-12-29 - Issue: observe_pool() Pandas Crash
**Status:** Known Issue ⚠️
**Layer:** Backend
**Severity:** Medium

**Symptoms:**
- `observe_pool()` function crashes with exit code 139
- Pool state calculation fails
- Dashboard health orb doesn't update properly
- Pool stats may be inaccurate

**Root Cause:**
- Pandas/numpy segmentation fault
- Likely version incompatibility or corrupted installation
- Occurs when processing CSV data in observe_pool()

**Workaround:**
- All other functionality works
- Matter browsing, synthesis, visualizations unaffected
- Can skip dashboard for now

**Fix Needed:**
```bash
# Try reinstalling pandas/numpy
cd api
pip uninstall pandas numpy
pip install pandas numpy

# Or try different versions
pip install pandas==2.0.3 numpy==1.24.3
```

**Prevention:**
- Pin dependency versions in requirements.txt
- Test observe_pool() after any dependency updates
- Consider alternative CSV processing if pandas issues persist

---

## Resolved Issues

### 2025-12-29 - Issue: Data Not Showing in Frontend
**Status:** Resolved ✅
**Layer:** Data
**Severity:** High

**Symptoms:**
- Import successful but matter list empty
- API returned empty array
- CSV file existed with 64 entries
- Frontend showed "No matter found"

**Root Cause:**
- Backend was auto-generating empty CSV files in `/api/data/`
- Actual imported data was in `/data/` (project root)
- `operations.py` used relative path `Path("data")` which resolved to `/api/data/` when running from `/api/`
- Routes used `Path(__file__).parent.parent.parent / "data"` which correctly pointed to project root
- Mismatch caused backend to read empty files

**Fix Applied:**
1. Removed `/api/data/` directory entirely
2. Updated `operations.py` to use absolute path: `Path(__file__).parent / "data"`
3. Ensured single source of truth: `/data/` at project root
4. Restarted backend to reload CSV files
5. Verified data appeared in frontend

**Files Changed:**
- `operations.py` - Updated DATA_DIR path

**Prevention:**
- Use absolute paths relative to project root consistently
- Document data directory location in SUBSTRATE.md
- Add data directory check to `tend` command
- Never create multiple data directories

**Related Issues:** None (first occurrence)

---

### 2025-12-29 - Issue: npm install Permission Errors
**Status:** Resolved ✅
**Layer:** Frontend
**Severity:** Low

**Symptoms:**
- `npm install plotly.js-dist-min` failed with EPERM
- `npm run dev` failed with operation not permitted
- Sandbox restrictions blocking file operations

**Root Cause:**
- Cursor sandbox restrictions on node_modules
- Network access blocked for npm registry
- File system permissions limited

**Fix Applied:**
- Ran commands with `required_permissions: ['all']`
- Bypassed sandbox for npm operations
- Completed successfully

**Prevention:**
- Always use `required_permissions: ['all']` for npm commands
- Same for pip install commands
- Document in operational commands

**Related Issues:** Common with sandboxed environments

---

### 2025-12-29 - Issue: Backend Address Already in Use
**Status:** Resolved ✅
**Layer:** Backend
**Severity:** Low

**Symptoms:**
- `[Errno 48] Address already in use` on port 8000
- Couldn't restart backend
- Previous uvicorn process still running

**Root Cause:**
- Backend was already running from previous start
- Attempted to start second instance on same port
- Process not properly killed

**Fix Applied:**
- Verified backend was actually running and accessible
- Left existing process running
- Confirmed it was serving data correctly

**Prevention:**
- Check for running processes before starting: `lsof -i :8000`
- Kill existing process if needed: `kill -9 $(lsof -t -i:8000)`
- Use `--reload` flag so single process handles changes
- Document in startup procedures

**Related Issues:** Common during development

---

## Issue Templates

### New Issue Template
```markdown
## [Date] - Issue: [Brief Description]
**Status:** Investigating | Resolved | Workaround | Known Issue
**Layer:** Backend | Frontend | Data | Integration
**Severity:** Critical | High | Medium | Low

**Symptoms:**
- What's broken
- Error messages
- Affected features

**Root Cause:** [If known]
**Fix Applied:** [If resolved]
**Workaround:** [If temporary solution]
**Prevention:** [How to avoid in future]
**Related Issues:** [Links to similar problems]
```

---

## Prevention Strategies

### For CSV Errors
- Always validate CSV format before import
- Use frontend import (automatic validation)
- Test with small batches first
- Keep backups before bulk operations
- Never edit CSV in Excel (use text editor)

### For Code Errors
- Test changes before committing
- Run `tend` command after modifications
- Check browser console and terminal output
- Follow TypeScript types strictly
- Use linter and fix warnings

### For Data Loss
- Daily backups to separate location
- Git commit data directory regularly
- Export before major changes
- Test with copies, not originals
- Verify imports before deleting sources

### For Integration Issues
- Keep API contract documented
- Test endpoints after changes
- Verify proxy configuration
- Check CORS settings
- Hard refresh frontend after backend changes

---

## Recurring Issues

None yet - will track patterns here.

---

## Last Updated
2025-12-29 - Initial contamination log




