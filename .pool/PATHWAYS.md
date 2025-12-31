# PATHWAYS — Operations Reference

## Core Operations

### 1. FEED — Add Memory Matter

**Purpose:** Add new memory matter to the pool

**Methods:**

**A. Via Frontend Import (Recommended)**
1. Navigate to `/import`
2. Drop CSV file or paste content
3. Review preview and validation
4. Click "Import"
5. Data appends to `/data/memory_matter.csv`

**B. Via Backend CLI**
```bash
cd /path/to/memory-pool
python pool.py feed \
  --timestamp "2024-12-29" \
  --source journal \
  --raw "Memory content here" \
  --layers "work|self" \
  --tags "tag1,tag2" \
  --toxicity 3 \
  --nutrient 4
```

**C. Direct CSV Edit**
1. Open `/data/memory_matter.csv`
2. Add row following schema (see MEMBRANE.md)
3. Ensure proper quoting and formatting
4. Save file
5. Refresh frontend

---

### 2. OBSERVE — Check Pool State

**Purpose:** View pool health and statistics

**Methods:**

**A. Via Frontend Dashboard**
1. Navigate to `/` (home)
2. View health orb, stats, distress signals
3. Check recent activity

**B. Via Backend CLI**
```bash
python pool.py observe
```

**C. Via API**
```bash
curl http://localhost:8000/api/pool/state
curl http://localhost:8000/api/pool/stats
```

---

### 3. HARVEST — Create Synthesis

**Purpose:** Extract insights from memory matter

**Methods:**

**A. Via Frontend (Recommended)**
1. Navigate to `/matter`
2. Select multiple matter entries (checkboxes)
3. Click "Synthesize" or go to `/synthesize`
4. Click "Harvest from N selected"
5. Choose synthesis type (medicine/material/fuel/toxin/unknown)
6. Fill in label, description, application
7. Set concentration (1-5)
8. Confirm harvest

**B. Via Backend CLI**
```bash
python pool.py harvest \
  --type medicine \
  --from "mm_001,mm_002" \
  --concentration 4 \
  --label "Insight Name" \
  --description "What it is" \
  --application "What it's for"
```

---

### 4. QUERY — Search Memory Matter

**Purpose:** Find specific memory matter

**Methods:**

**A. Via Frontend (Recommended)**
1. Navigate to `/matter`
2. Use search bar for fulltext search
3. Use filter dropdowns for:
   - Layers (work/self/relational/environmental/financial)
   - Tags
   - Toxicity range
   - Nutrient range
   - Date range
   - Source type
   - Decay state
4. Use sort controls
5. Results update in real-time

**B. Via Backend CLI**
```bash
python pool.py query \
  --layer work \
  --tag burnout \
  --min-toxicity 3 \
  --after 2024-01-01
```

**C. Via API**
```bash
curl 'http://localhost:8000/api/matter?layer=work&tag=burnout&min_toxicity=3'
```

---

### 5. VISUALIZE — See Patterns

**Purpose:** Understand pool patterns and connections

**Methods:**

**A. Via Frontend (Recommended)**
1. Navigate to `/visualize`
2. View all 5 visualizations:
   - Timeline: Density histogram over time
   - Heatmap: Layers × months
   - Scatter: Toxicity vs nutrient
   - Tag Network: Tag co-occurrence
   - Synthesis Graph: Matter → synthesis flow
3. Click expand button for fullscreen
4. Hover for details

**B. Via Backend CLI**
```bash
python viz.py
# Generates PNG files in /visualizations/
```

---

### 6. EXPORT — Backup Data

**Purpose:** Download data for backup or external use

**Methods:**

**A. Via Frontend**
1. Navigate to any page
2. Click export button (if available)
3. Choose CSV or JSON format
4. File downloads to browser

**B. Via API**
```bash
# Export as CSV
curl http://localhost:8000/api/export/matter.csv -o memory_matter.csv
curl http://localhost:8000/api/export/synthesis.csv -o synthesis_outputs.csv

# Export as JSON
curl http://localhost:8000/api/export/matter.json -o memory_matter.json
curl http://localhost:8000/api/export/synthesis.json -o synthesis_outputs.json
```

**C. Direct File Copy**
```bash
cp data/memory_matter.csv ~/backups/
cp data/synthesis_outputs.csv ~/backups/
cp data/pool_states.csv ~/backups/
```

---

## Startup Procedures

### Start Backend
```bash
cd /path/to/memory-pool/api
python -m uvicorn main:app --reload --port 8000
```

### Start Frontend
```bash
cd /path/to/memory-pool/frontend
npm run dev
```

### Check Health
```bash
# Backend
curl http://localhost:8000/api/health

# Frontend
curl http://localhost:5173/
```

---

## Common Workflows

### Daily Review
1. Open http://localhost:5173
2. Navigate to `/` (dashboard)
3. Check pool health
4. Review recent activity
5. Navigate to `/visualize` for patterns

### Add Memories from Claude
1. Ask Claude to format memories as CSV
2. Copy CSV output
3. Navigate to `/import`
4. Paste into text area
5. Click "Parse CSV"
6. Review preview
7. Click "Import"

### Create Weekly Synthesis
1. Navigate to `/matter`
2. Filter by date range (last 7 days)
3. Select relevant entries
4. Click "Synthesize"
5. Create synthesis output
6. Review in `/synthesize`

### Troubleshooting
1. Check both servers are running
2. Verify `/data/` directory has CSV files
3. Check browser console for errors
4. Check terminal for backend errors
5. Verify CSV format matches schema

---

## Last Updated
2025-12-29 - Initial operations documentation




