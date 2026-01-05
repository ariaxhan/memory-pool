# WORKFLOWS — Common Operations

## Daily Workflows

### Morning Startup

**Purpose:** Get the pool running for the day

**Steps:**
```bash
# 1. Navigate to project
cd ~/path/to/memory-pool

# 2. Start backend
cd api
python -m uvicorn main:app --reload --port 8000 &

# 3. Start frontend
cd ../frontend
npm run dev &

# 4. Open browser
open http://localhost:5173

# 5. Check health
# Navigate to dashboard, verify no errors
```

**Expected Result:** Both servers running, frontend accessible, no errors

---

### Daily Review

**Purpose:** Check pool state and recent activity

**Steps:**
1. Open http://localhost:5173
2. View dashboard (/) for health overview
3. Check distress signals
4. Review recent activity
5. Navigate to /visualize for patterns
6. Note any insights for synthesis

**Time:** 5-10 minutes

---

### End of Day Shutdown

**Purpose:** Clean shutdown and backup

**Steps:**
```bash
# 1. Export data (optional)
curl http://localhost:8000/api/export/matter.csv -o ~/backups/matter_$(date +%Y%m%d).csv

# 2. Stop servers
# Ctrl+C in both terminals

# 3. Commit changes (if any)
git add data/
git commit -m "Daily update: $(date +%Y-%m-%d)"

# 4. Update CULTURE_LOG.md with session summary
```

---

## Data Entry Workflows

### Add Single Memory (Frontend)

**Purpose:** Quick entry of one memory

**Steps:**
1. Navigate to /import
2. Click "Paste CSV" tab
3. Enter single row:
   ```csv
   mm_XXX,2024-12-29,exact,journal,2025-12-29,"Memory here",self,"tag1,tag2",3,4,fresh,"",""
   ```
4. Click "Parse CSV"
5. Review preview
6. Click "Import 1 entry"
7. Navigate to /matter to verify

**Time:** 2-3 minutes

---

### Bulk Import from Claude

**Purpose:** Import multiple memories formatted by Claude

**Steps:**
1. Ask Claude: "Format these memories as CSV for import"
2. Claude outputs CSV rows
3. Copy output (without code blocks)
4. Navigate to http://localhost:5173/import
5. Paste into text area
6. Click "Parse CSV"
7. Review preview and validation errors
8. Fix any errors in text area
9. Click "Import N entries"
10. Wait for success animation
11. Navigate to /matter to verify

**Time:** 5-10 minutes for 10-20 entries

---

### Manual CSV Edit

**Purpose:** Direct CSV editing for advanced users

**Steps:**
```bash
# 1. Open CSV in text editor (NOT Excel!)
code data/memory_matter.csv

# 2. Add row at end, following format
# Ensure proper quoting, no extra line breaks

# 3. Save file

# 4. Restart backend to reload
# Kill uvicorn, restart

# 5. Hard refresh frontend
# Cmd+Shift+R (Mac) or Ctrl+Shift+R (Windows)

# 6. Verify in /matter page
```

**Time:** 3-5 minutes

---

## Synthesis Workflows

### Create Weekly Synthesis

**Purpose:** Extract patterns from past week

**Steps:**
1. Navigate to /matter
2. Set date filter: last 7 days
3. Review entries, select related ones (checkboxes)
4. Click "Synthesize" button
5. Click "Harvest from N selected"
6. Step 1: Choose type (usually medicine or material)
7. Step 2: Fill in:
   - Label: "Week of [date]: [pattern name]"
   - Description: What you noticed
   - Application: How to use this insight
8. Step 3: Set concentration (1-5 based on confidence)
9. Review summary
10. Click "Harvest"
11. Watch bloom animation ✨
12. Navigate to /synthesize to view

**Time:** 10-15 minutes

---

### Pattern Recognition Synthesis

**Purpose:** Identify recurring pattern across time

**Steps:**
1. Navigate to /matter
2. Search for person, theme, or tag
3. Sort by date (oldest first)
4. Select all relevant entries
5. Navigate to /synthesize
6. Click "Harvest from N selected"
7. Choose type:
   - TOXIN if harmful pattern
   - MEDICINE if healing insight
   - MATERIAL if building block
8. Label clearly: "[Pattern Name]: [Brief Description]"
9. Description: Detailed explanation of pattern
10. Application: How to use this knowledge
11. Set concentration based on clarity (usually 4-5 for clear patterns)
12. Harvest

**Time:** 15-20 minutes

---

## Analysis Workflows

### Monthly Review

**Purpose:** Comprehensive pool analysis

**Steps:**
1. Navigate to /visualize
2. Review Timeline:
   - Are there gaps in data?
   - Any unusual density periods?
3. Review Heatmap:
   - Which layers most active?
   - Any seasonal patterns?
4. Review Scatter:
   - Toxicity/nutrient distribution
   - Any concerning clusters?
5. Review Tag Network:
   - What themes emerge?
   - Any surprising connections?
6. Review Synthesis Graph:
   - Which matter most synthesized?
   - Any orphaned matter?
7. Navigate to /synthesize
8. Review all synthesis outputs
9. Update concentrations if needed
10. Create meta-synthesis if patterns emerge
11. Document insights in personal notes

**Time:** 30-45 minutes

---

### Find Related Memories

**Purpose:** Locate memories connected to specific topic

**Steps:**
1. Navigate to /matter
2. Use search bar for fulltext search
3. Or use tag filter for specific tags
4. Or use layer filter for life areas
5. Review results
6. Click on entries for detail view
7. Check "linked_matter" field for explicit connections
8. Note IDs of related entries
9. Consider creating synthesis if pattern emerges

**Time:** 5-10 minutes

---

## Maintenance Workflows

### Weekly Health Check

**Purpose:** Ensure system is healthy

**Steps:**
```bash
# Use tend command checklist:

# Backend Health
curl http://localhost:8000/api/health
curl http://localhost:8000/api/matter?limit=1

# Frontend Health
open http://localhost:5173
# Check browser console (F12) for errors

# Data Integrity
wc -l data/memory_matter.csv
# Verify count matches expectations

# Integration
# Test import with small CSV
# Test export download

# Record results in CULTURE_LOG.md
```

**Time:** 10-15 minutes

---

### Backup Data

**Purpose:** Create backup of all pool data

**Steps:**
```bash
# 1. Create backup directory
mkdir -p ~/backups/memory-pool/$(date +%Y%m%d)

# 2. Copy data files
cp data/*.csv ~/backups/memory-pool/$(date +%Y%m%d)/

# 3. Export via API (optional)
curl http://localhost:8000/api/export/matter.json \
  -o ~/backups/memory-pool/$(date +%Y%m%d)/matter.json

# 4. Verify backup
ls -lh ~/backups/memory-pool/$(date +%Y%m%d)/

# 5. Optional: Commit to git
git add data/
git commit -m "Backup: $(date +%Y-%m-%d)"
git push
```

**Time:** 5 minutes

---

### Restore from Backup

**Purpose:** Recover data after corruption or loss

**Steps:**
```bash
# 1. Stop both servers
# Ctrl+C in terminals

# 2. Backup current state (even if corrupted)
cp -r data/ data_corrupted_$(date +%Y%m%d)/

# 3. Restore from backup
cp ~/backups/memory-pool/YYYYMMDD/*.csv data/

# 4. Verify files
ls -lh data/
head -2 data/memory_matter.csv

# 5. Restart servers
cd api && python -m uvicorn main:app --reload --port 8000
cd frontend && npm run dev

# 6. Verify in frontend
open http://localhost:5173/matter
# Check data is present and correct
```

**Time:** 10 minutes

---

## Development Workflows

### Add New Feature

**Purpose:** Extend pool functionality

**Steps:**
1. Document in `.pool/CULTURE_LOG.md`:
   ```markdown
   ## [Date] - Feature: [Name]
   **Status:** Planning
   **Layer:** Backend/Frontend/Both
   **Scope:** Brief description
   ```

2. Identify affected files

3. Implement feature:
   - Backend: Edit `api/routes/*.py` or `operations.py`
   - Frontend: Create/edit components in `src/lib/components/`
   - Both: Update API contract in both layers

4. Test thoroughly:
   - Manual testing in browser
   - Check console for errors
   - Test edge cases

5. Update documentation:
   - `.pool/SUBSTRATE.md` if architecture changed
   - `.pool/MEMBRANE.md` if schema changed
   - `.pool/PATHWAYS.md` if operations changed

6. Record completion in CULTURE_LOG.md

7. Run `tend` command to verify system health

**Time:** 2-4 hours depending on complexity

---

### Fix Bug

**Purpose:** Resolve system issue

**Steps:**
1. Document in `.pool/CONTAMINATION_LOG.md`:
   ```markdown
   ## [Date] - Issue: [Brief Description]
   **Status:** Investigating
   **Symptoms:** What's broken
   ```

2. Reproduce the issue

3. Identify root cause:
   - Check browser console
   - Check terminal output
   - Check CSV data
   - Check API responses

4. Apply fix:
   - Minimal change to resolve
   - Avoid introducing new issues

5. Test fix thoroughly

6. Update CONTAMINATION_LOG.md with resolution

7. Run `tend` command to verify

**Time:** 30 minutes - 2 hours

---

## Export Workflows

### Export for External Analysis

**Purpose:** Get data into other tools

**Steps:**
```bash
# Export as CSV (for Excel, R, Python)
curl http://localhost:8000/api/export/matter.csv -o matter_export.csv
curl http://localhost:8000/api/export/synthesis.csv -o synthesis_export.csv

# Export as JSON (for JavaScript, APIs)
curl http://localhost:8000/api/export/matter.json -o matter_export.json
curl http://localhost:8000/api/export/synthesis.json -o synthesis_export.json

# Use in external tool
python analyze.py matter_export.csv
# or
open matter_export.csv  # Opens in Excel/Numbers
```

**Time:** 2 minutes

---

### Share Subset of Data

**Purpose:** Export filtered data for sharing

**Steps:**
1. Navigate to /matter
2. Apply filters for desired subset
3. Note the filter parameters
4. Use API with same filters:
   ```bash
   curl 'http://localhost:8000/api/matter?layer=work&min_toxicity=4' \
     | python3 -m json.tool > work_high_toxicity.json
   ```
5. Or manually select and copy from frontend
6. Share exported file

**Time:** 5 minutes

---

## Last Updated
2025-12-29 - Initial workflows documentation







