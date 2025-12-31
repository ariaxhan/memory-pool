# Synthesis Pool — Personal Data Archaeology System

A living memory substrate that metabolizes raw inputs (journals, recall, artifacts) into usable outputs (patterns, insights, resolutions).

## Overview

The **Synthesis Pool** is a metaphorical data infrastructure for processing life data. It treats memories and experiences as "matter" that can be fed into a pool, where they undergo synthesis to produce insights, patterns, and resolutions.

### Core Metaphor

- **Memory Matter**: Raw inputs (journal entries, recalled memories, artifacts)
- **Pool**: The processing substrate that metabolizes inputs
- **Synthesis Outputs**: Distilled insights, patterns, and resolutions
- **Pool States**: Health snapshots tracking the pool's condition over time

## Installation

The Synthesis Pool has two interfaces: a **CLI tool** (terminal-based) and a **Web App** (browser-based). You can use either or both.

### Prerequisites

- Python 3.11+
- Node.js 18+ and npm (only needed for web app)

### Setup

```bash
# 1. Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 2. Install Python dependencies
pip install -r requirements.txt

# 3. Initialize data directory (creates CSV files)
python pool.py observe

# 4. (Optional) If using web app, install API and frontend dependencies
cd api && pip install -r requirements.txt
cd ../frontend && npm install
cd ..
```

## Quick Start

### Option A: CLI Tool (Terminal-Based)

Use the `pool.py` command-line tool for quick data entry and processing:

```bash
# Feed a memory to the pool
python pool.py feed \
  --date 2024-12-15 \
  --source journal \
  --raw "Difficult conversation with manager about project scope" \
  --layers work|self \
  --tags conflict,growth,boundaries \
  --toxicity 4 \
  --nutrient 3

# Observe pool state
python pool.py observe

# Query memories
python pool.py query --layer work --after 2024-01-01

# Harvest a synthesis
python pool.py harvest \
  --type medicine \
  --from mm_001,mm_004 \
  --concentration 4 \
  --label "Boundary Protocol" \
  --description "Framework for maintaining work boundaries" \
  --application "Prevent burnout in future roles"

# Generate visualizations (saved to visualizations/)
python pool.py viz all
```

### Option B: Web App (Browser-Based)

For a visual interface with interactive charts and easier data browsing:

```bash
# Terminal 1: Start the API backend
cd api
python -m uvicorn main:app --reload --port 8000

# Terminal 2: Start the frontend (in a new terminal)
cd frontend
npm run dev

# Open browser to: http://localhost:5173
```

**Web App Features:**

- Browse and filter memory matter with multi-column filters
- Create synthesis outputs with guided multi-step flow
- Interactive visualizations (timeline, heatmap, scatter, network graphs)
- CSV import/export via drag-and-drop or paste
- Pool health dashboard with distress signal detection

**Note:** The CLI and web app both use the same CSV files in `/data/`, so you can switch between them freely.

## Data Entities

### 1. Memory Matter (`memory_matter.csv`)

Raw inputs fed to the pool.

**Fields:**
- `id`: Unique identifier (mm_001, mm_002, etc.)
- `timestamp_actual`: When the event/memory occurred
- `timestamp_confidence`: exact | month | quarter | fuzzy
- `source_type`: journal | recall | artifact | external
- `source_date`: When this was fed to the pool
- `raw`: The actual content/description
- `layers`: Pipe-separated life domains (work|self|relational|environmental|financial)
- `tags`: Comma-separated freeform tags
- `toxicity`: 0-5, how much this hurt to process
- `nutrient_density`: 0-5, how much usable insight
- `decay_state`: fresh | composting | inert
- `pool_reaction`: What synthesis this triggered (optional)
- `linked_matter`: Related memory IDs (optional)

### 2. Synthesis Outputs (`synthesis_outputs.csv`)

What the pool has grown/produced.

**Fields:**
- `id`: Unique identifier (so_001, so_002, etc.)
- `type`: medicine | material | fuel | toxin | unknown
- `derived_from`: Source memory_matter IDs
- `concentration`: 1-5, potency
- `label`: Short name for this insight
- `description`: What this actually is
- `application`: What it's FOR
- `harvest_date`: When extracted

### 3. Pool States (`pool_states.csv`)

Snapshots of pool health over time.

**Fields:**
- `snapshot_date`: Date of snapshot
- `health`: thriving | stressed | traumatized | dissociated
- `matter_count`: Total memory_matter entries
- `active_synthesis`: What's currently being processed
- `distress_signals`: What the pool is signaling
- `contamination`: What's poisoning the process

## CLI Commands

### `feed` — Add Memory Matter

```bash
python pool.py feed \
  --date YYYY-MM-DD \
  --confidence [exact|month|quarter|fuzzy] \
  --source [journal|recall|artifact|external] \
  --raw "Description of memory" \
  --layers "layer1|layer2|..." \
  --tags "tag1,tag2,..." \
  --toxicity 0-5 \
  --nutrient 0-5 \
  [--decay fresh|composting|inert] \
  [--reaction "Pool reaction"] \
  [--linked "mm_001,mm_002"]
```

### `observe` — Generate Pool Snapshot

```bash
python pool.py observe [-v]
```

Analyzes current pool health, detects distress signals (timeline gaps, layer imbalances, toxicity concentrations), and saves a snapshot.

### `harvest` — Create Synthesis Output

```bash
python pool.py harvest \
  --type [medicine|material|fuel|toxin|unknown] \
  --from "mm_001,mm_002,..." \
  --concentration 1-5 \
  --label "Short name" \
  --description "What this is" \
  --application "What it's for"
```

### `query` — Search Memory Matter

```bash
python pool.py query \
  [--after YYYY-MM-DD] \
  [--before YYYY-MM-DD] \
  [--layer LAYER] \
  [--tag TAG] \
  [--min-toxicity 0-5] \
  [--max-toxicity 0-5] \
  [--min-nutrient 0-5] \
  [--max-nutrient 0-5] \
  [--source journal|recall|artifact|external] \
  [--limit N]
```

### `viz` — Generate Visualizations

```bash
# Generate specific visualization
python pool.py viz timeline    # Timeline density histogram
python pool.py viz heatmap     # Layer × month heatmap
python pool.py viz scatter     # Toxicity vs nutrient scatter
python pool.py viz tags        # Tag co-occurrence network
python pool.py viz network     # Synthesis network graph

# Generate all visualizations
python pool.py viz all
```

Visualizations are saved to `visualizations/` as interactive HTML files.

## File Structure

```
synthesis_pool/
├── data/
│   ├── memory_matter.csv
│   ├── synthesis_outputs.csv
│   └── pool_states.csv
├── raw/
│   └── journals/              # Optional: store source files
├── visualizations/
│   ├── timeline_density.html
│   ├── layer_heatmap.html
│   ├── toxicity_nutrient_scatter.html
│   ├── tag_cooccurrence.html
│   └── synthesis_network.html
├── pool.py                     # Main CLI
├── models.py                   # Data classes & validation
├── operations.py               # Core logic
├── viz.py                      # Visualization generators
├── requirements.txt
└── README.md
```

## Conceptual Framework

### Layers

Life domains that memories touch:
- **work**: Professional/career experiences
- **self**: Personal growth, identity, introspection
- **relational**: Connections with others
- **environmental**: Physical spaces, places, contexts
- **financial**: Money, resources, security

### Toxicity (0-5)

How painful/difficult this memory was to process:
- 0: Neutral, no distress
- 1-2: Mild discomfort
- 3: Moderate difficulty
- 4: Significant pain
- 5: Traumatic, overwhelming

### Nutrient Density (0-5)

How much usable insight this memory contains:
- 0: Empty, no value
- 1-2: Low insight
- 3: Moderate learning
- 4: High insight
- 5: Transformative understanding

### Synthesis Types

- **medicine**: Healing insights, resolutions
- **material**: Building blocks for future work
- **fuel**: Motivational energy, drive
- **toxin**: Patterns to avoid, warnings
- **unknown**: Unclear significance (yet)

### Pool Health States

- **thriving**: High nutrient density, low toxicity, active synthesis
- **stressed**: Moderate toxicity, some imbalances
- **traumatized**: High toxicity concentration
- **dissociated**: Empty or disconnected from input

## Example Workflow

```bash
# 1. Feed memories from a difficult period
python pool.py feed --date 2024-03-15 --source journal \
  --raw "Burnout hitting hard. Can't focus. Everything feels heavy." \
  --layers work|self --tags burnout,exhaustion --toxicity 5 --nutrient 2

python pool.py feed --date 2024-03-20 --source recall \
  --raw "Realized I've been saying yes to everything. No boundaries." \
  --layers work|self --tags boundaries,realization --toxicity 3 --nutrient 4

# 2. Observe the pool
python pool.py observe

# 3. Query related memories
python pool.py query --tag burnout --min-nutrient 3

# 4. Harvest a synthesis
python pool.py harvest --type medicine --from mm_001,mm_002 \
  --concentration 4 --label "Boundary Framework" \
  --description "System for protecting energy and time" \
  --application "Implement in next role to prevent burnout"

# 5. Visualize patterns
python pool.py viz all
```

## Design Philosophy

- **CSV-based**: Simple, portable, human-readable
- **Metaphor-driven**: Uses evocative language (feed, harvest, toxicity) to make data processing more intuitive
- **Validation**: Enum fields and range checks prevent bad data
- **Visualization**: Interactive Plotly charts for pattern discovery
- **CLI-first**: Quick, scriptable, composable

## Future Enhancements

- Interactive TUI for feeding memories (using `rich`/`textual`)
- Export to Obsidian-compatible markdown
- JSON export alongside CSV
- Pool "mood" indicator based on recent ratios
- Automated pattern detection
- Timeline gap detection and prompts

---

**Built for processing one year of life data (December 2024 — December 2025)**

