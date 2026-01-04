# Synthesis Pool

A personal memory archaeology system that helps you process, understand, and transform your life experiences. Everything runs locally - your data never leaves your machine.

## What It Does

Synthesis Pool treats your memories and journal entries as "memory matter" that can be analyzed, connected, and synthesized into insights. It uses a local AI (Ollama) to help you discover patterns across your experiences.

**Key Features:**
- Store and analyze memories with emotional metadata (toxicity, nutrient density)
- Chat with your memories using local AI
- Discover recurring patterns across your experiences
- Synthesize multiple memories into actionable insights
- Privacy first - everything runs locally, no cloud, no tracking

### The Metaphor

Think of your memories as organic material in a biological pool. Some are toxic (painful experiences), others are nutrient-rich (growth moments). The pool processes this matter, and you can harvest synthesized insights - medicine for healing, material for building, fuel for motivation, or toxins to process carefully.

## Quick Start

**New to coding?** See [SETUP_GUIDE.md](./SETUP_GUIDE.md) for step-by-step instructions with AI prompts you can use.

### Prerequisites

- Python 3.11+
- Node.js 18+ and npm
- Ollama (for local AI - https://ollama.ai)

### Setup

```bash
# 1. Install and start Ollama
# Download from https://ollama.ai, then:
ollama pull llama3.2
ollama serve  # Keep this running in a terminal

# 2. Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install Python dependencies
pip install -r requirements.txt
cd api && pip install -r requirements.txt && cd ..

# 4. Install frontend dependencies
cd frontend && npm install && cd ..

# 5. Initialize data directory
python pool.py observe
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

**Pool states are snapshots of your memory pool's health over time.** Think of them as regular check-ups that analyze the current state of your memories and detect patterns, issues, and overall pool vitality.

#### What Pool States Track

Each pool state snapshot captures:

1. **Health Status** (`health`): Overall pool condition
   - `thriving`: High nutrient density (avg > 3.5), low toxicity
   - `stressed`: Moderate toxicity (avg > 3) or low nutrients
   - `traumatized`: High toxicity (avg > 4)
   - `dissociated`: Empty pool or severe issues

2. **Matter Count** (`matter_count`): Total number of memories in the pool

3. **Active Synthesis** (`active_synthesis`): What the pool is currently processing
   - Tracks recent high-nutrient entries (nutrient ≥ 4 from past 7 days)
   - Shows integration activity for recent memories

4. **Distress Signals** (`distress_signals`): Issues detected in the pool
   - **Timeline gaps**: Periods > 30 days with no memories
   - **Layer imbalances**: One life domain has 3× more entries than others
   - **High toxicity concentration**: > 30% of memories have toxicity ≥ 4

5. **Contamination** (`contamination`): Quality concerns
   - High average toxicity (> 3.5)
   - Low nutrient density (< 2)

#### Why Pool States Matter

- **Track Evolution**: See how your pool health changes as you add memories
- **Detect Patterns**: Identify recurring issues (timeline gaps, layer imbalances)
- **Enable ML Predictions**: Temporal diversity in pool states enables health forecasting
- **Monitor Progress**: Watch your pool become healthier as you process difficult memories

#### Creating Pool States

**CLI:**
```bash
python pool.py observe [-v]
```

**Web App:**
- Click "Create Snapshot" button on the Observe page
- Or visit the Pool States History page and click "🔍 Create Snapshot"

**Automatic Creation:**
- Pool states are automatically created when you call the `/pool/state` API endpoint
- The `observe` command creates a snapshot each time it runs

#### Viewing Pool State History

**Web App:**
- Navigate to **History** in the sidebar (📊 icon)
- View interactive charts showing:
  - Health status over time
  - Matter count growth
  - Health distribution (pie chart)
  - Distress signals timeline
- See detailed table of all snapshots with expandable distress signals

**CLI:**
- Pool states are saved to `data/pool_states.csv`
- View with any CSV tool or `cat data/pool_states.csv`

#### Generating Historical Pool States

If all your pool states are from the same date (limiting ML capabilities), you can generate historical snapshots:

```bash
# Generate monthly snapshots for 2024
python generate_historical_states.py --start 2024-01-01 --end 2024-12-31 --frequency monthly

# Generate weekly snapshots for last 6 months
python generate_historical_states.py --start 2024-07-01 --end 2024-12-31 --frequency weekly

# Preview without saving
python generate_historical_states.py --start 2024-01-01 --end 2024-12-31 --frequency monthly --dry-run

# Clear existing states and regenerate
python generate_historical_states.py --start 2024-01-01 --end 2024-12-31 --frequency monthly --clear-existing
```

This script analyzes what your pool looked like at different points in time based on when memories were added (`source_date`), creating temporal diversity for ML training.

#### Best Practices

1. **Create snapshots regularly** (weekly or after major memory imports)
2. **Track temporal diversity** for better ML predictions
3. **Monitor distress signals** to identify areas needing attention
4. **Compare snapshots** to see how pool health evolves
5. **Generate historical states** if starting with existing memories

**Fields:**
- `snapshot_date`: Date of snapshot (YYYY-MM-DD)
- `health`: thriving | stressed | traumatized | dissociated
- `matter_count`: Total memory_matter entries
- `active_synthesis`: What's currently being processed
- `distress_signals`: Detected issues (semicolon-separated)
- `contamination`: Quality concerns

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

## Getting Help

- **In the app**: Click on **Handbook** in the navigation for detailed guides
- **Setup issues**: See [SETUP_GUIDE.md](./SETUP_GUIDE.md) for AI-assisted troubleshooting
- **Bug reports**: Open an issue on GitHub

## Contributing

Contributions are welcome! This is a personal project turned open source, so:
- Keep it privacy-focused (no telemetry, no cloud requirements)
- Maintain the metaphor-driven design
- Test changes locally before submitting

## License

MIT License - Use freely, modify as needed.

---

**Privacy note:** Your data stays on your machine. There are no accounts, no cloud sync, and no tracking.

