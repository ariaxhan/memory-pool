# MEMBRANE — Data Schemas

## CSV Format Specifications

### memory_matter.csv

**Columns:**
```csv
id,timestamp_actual,timestamp_confidence,source_type,source_date,raw,layers,tags,toxicity,nutrient_density,decay_state,pool_reaction,linked_matter
```

**Field Specifications:**

| Field | Type | Format | Required | Description |
|-------|------|--------|----------|-------------|
| `id` | string | `mm_NNN` | Yes | Unique identifier, auto-increment |
| `timestamp_actual` | date | `YYYY-MM-DD` | Yes | When the memory occurred |
| `timestamp_confidence` | enum | `exact\|month\|quarter\|fuzzy` | Yes | Confidence in timestamp |
| `source_type` | enum | `journal\|recall\|artifact\|external\|fiction` | Yes | Origin of memory |
| `source_date` | date | `YYYY-MM-DD` | Yes | When memory was fed to pool |
| `raw` | text | Quoted if contains commas | Yes | The actual memory content |
| `layers` | string | Pipe-separated: `work\|self\|relational\|environmental\|financial` | Yes | Life layers affected |
| `tags` | string | Comma-separated within quotes | Yes | Searchable tags |
| `toxicity` | integer | `0-5` | Yes | Emotional toxicity level |
| `nutrient_density` | integer | `0-5` | Yes | Growth/insight potential |
| `decay_state` | enum | `fresh\|composting\|inert` | Yes | Processing state |
| `pool_reaction` | text | Quoted, nullable | No | Pool's interpretation |
| `linked_matter` | string | Comma-separated IDs, nullable | No | Related matter IDs |

**Example:**
```csv
mm_001,2024-12-21,exact,journal,2025-12-29,"Had a wonderful conversation with a friend about our shared interests",self|relational,"friendship,connection,joy",0,5,fresh,Meaningful connection moment,mm_002
```

### synthesis_outputs.csv

**Columns:**
```csv
id,type,derived_from,concentration,label,description,application,harvest_date
```

**Field Specifications:**

| Field | Type | Format | Required | Description |
|-------|------|--------|----------|-------------|
| `id` | string | `so_NNN` | Yes | Unique identifier |
| `type` | enum | `medicine\|material\|fuel\|toxin\|unknown` | Yes | Synthesis category |
| `derived_from` | string | Comma-separated matter IDs | Yes | Source matter |
| `concentration` | integer | `1-5` | Yes | Potency/intensity |
| `label` | string | Short name | Yes | Synthesis title |
| `description` | text | Quoted | Yes | What it is |
| `application` | text | Quoted | Yes | What it's for |
| `harvest_date` | date | `YYYY-MM-DD` | Yes | When synthesized |

**Example:**
```csv
so_001,medicine,mm_001|mm_002,4,"Consent as Revelation","Recognition that consent-based intimacy exists outside transactional patterns","Apply to future relationship evaluation"
```

### pool_states.csv

**Columns:**
```csv
snapshot_date,health,matter_count,active_synthesis,distress_signals,contamination
```

**Field Specifications:**

| Field | Type | Format | Description |
|-------|------|--------|-------------|
| `snapshot_date` | date | `YYYY-MM-DD` | When pool was observed |
| `health` | enum | `thriving\|stressed\|traumatized\|dissociated` | Pool health state |
| `matter_count` | integer | Number | Total matter entries |
| `active_synthesis` | text | Quoted | Current synthesis activity |
| `distress_signals` | text | Semicolon-separated, quoted | Detected issues |
| `contamination` | text | Quoted, nullable | Contamination details |

## API Data Contract

### Request/Response Formats

All API endpoints use JSON for requests and responses, but the underlying data is CSV-native.

**Matter Object:**
```typescript
{
  id: string;
  timestamp_actual: string;  // ISO date
  timestamp_confidence: string;
  source_type: string;
  source_date: string;  // ISO date
  raw: string;
  layers: string;  // pipe-separated
  tags: string;  // comma-separated
  toxicity: number;  // 0-5
  nutrient_density: number;  // 0-5
  decay_state: string;
  pool_reaction: string;
  linked_matter: string;  // comma-separated IDs
}
```

**Synthesis Object:**
```typescript
{
  id: string;
  type: string;
  derived_from: string;  // comma-separated IDs
  concentration: number;  // 1-5
  label: string;
  description: string;
  application: string;
  harvest_date: string;  // ISO date
}
```

**Pool State Object:**
```typescript
{
  snapshot_date: string | null;
  health: 'thriving' | 'stressed' | 'traumatized' | 'dissociated';
  matter_count: number;
  active_synthesis: string;
  distress_signals: string;
  contamination: string;
}
```

## Validation Rules

### Frontend Validation (csv.ts)
- Checks required fields
- Validates date formats (YYYY-MM-DD)
- Validates enums (source_type, timestamp_confidence, decay_state)
- Validates ranges (toxicity 0-5, nutrient_density 0-5)
- Returns ValidationError[] for display

### Backend Validation (models.py)
- Pydantic models enforce types
- Enums defined for all categorical fields
- Date parsing with error handling
- CSV read/write with pandas

## Import/Export Flow

**Import:**
1. User drops CSV file or pastes content
2. Frontend parses with `parseCSV()` (csv.ts)
3. Frontend validates with `validateMatterRows()`
4. User reviews preview and errors
5. Frontend POSTs to `/api/matter/import`
6. Backend validates and appends to CSV
7. Frontend refreshes matter list

**Export:**
1. User clicks export button
2. Frontend requests `/api/export/matter.csv` or `.json`
3. Backend reads CSV and streams response
4. Browser downloads file

## Data Integrity

**Constraints:**
- IDs must be unique within each CSV
- Dates must be valid ISO format
- Linked matter IDs should exist (soft constraint)
- CSV files are the source of truth
- No database - CSV native

**Backup Strategy:**
- CSV files are in `/data/`
- Git tracks changes
- Export functionality for manual backups
- iCloud sync (if enabled on Mac)

## Last Updated
2025-12-29 - Initial schema documentation




