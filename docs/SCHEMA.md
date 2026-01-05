# ● SCHEMA | Data Structures

## → Memory Matter (memory_matter.csv)

| Field | Type | Description |
|-------|------|-------------|
| id | mm_NNN | Unique identifier |
| timestamp_actual | YYYY-MM-DD | When memory occurred |
| timestamp_confidence | exact\|month\|quarter\|fuzzy | Certainty level |
| source_type | string | Origin type (dynamic) |
| source_date | YYYY-MM-DD | When fed to pool |
| raw | text | Memory content |
| layers | pipe-separated | work\|self\|relational\|environmental\|financial |
| tags | comma-separated | Freeform tags |
| toxicity | 0-5 | Pain level |
| nutrient_density | 0-5 | Insight value |
| decay_state | fresh\|composting\|inert | Processing state |
| pool_reaction | text | Pool interpretation |
| linked_matter | comma-separated | Related mm_IDs |

## → Synthesis Outputs (synthesis_outputs.csv)

| Field | Type | Description |
|-------|------|-------------|
| id | so_NNN | Unique identifier |
| type | medicine\|material\|fuel\|toxin\|unknown | Output category |
| derived_from | comma-separated | Source mm_IDs |
| concentration | 1-5 | Potency level |
| label | string | Short name |
| description | text | What it is |
| application | text | What it's for |
| harvest_date | YYYY-MM-DD | Creation date |

## → Pool States (pool_states.csv)

| Field | Type | Description |
|-------|------|-------------|
| snapshot_date | YYYY-MM-DD | Observation date |
| health | thriving\|stressed\|traumatized\|dissociated | Pool condition |
| matter_count | int | Total entries |
| active_synthesis | text | Current processing |
| distress_signals | text | Detected issues |
| contamination | text | Problems |

## → Sample Data Files

See `data.example/` for empty CSV templates with correct headers.
