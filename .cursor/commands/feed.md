# feed — Add Memory Matter

Add new memory matter to the pool via CLI or guide user through frontend import.

## What This Does

Adds memory matter entries to `/data/memory_matter.csv` using the proper schema.

## Usage

### Method 1: Frontend Import (Recommended)

Guide user to:
1. Open http://localhost:5173/import
2. Drop CSV file or paste content
3. Review validation and preview
4. Click "Import"

### Method 2: Backend CLI

```bash
cd /path/to/memory-pool
python pool.py feed \
  --timestamp "2024-12-29" \
  --confidence exact \
  --source journal \
  --raw "Memory content here" \
  --layers "work|self" \
  --tags "tag1,tag2,tag3" \
  --toxicity 3 \
  --nutrient 4 \
  --decay fresh
```

### Method 3: Direct CSV Edit

```bash
# Open the CSV
open data/memory_matter.csv

# Add row following this format:
# mm_XXX,YYYY-MM-DD,exact,journal,YYYY-MM-DD,"content",work|self,"tag1,tag2",3,4,fresh,"",""
```

## CSV Format

```csv
id,timestamp_actual,timestamp_confidence,source_type,source_date,raw,layers,tags,toxicity,nutrient_density,decay_state,pool_reaction,linked_matter
mm_065,2024-12-29,exact,journal,2025-12-29,"Memory content here",self|relational,"tag1,tag2",3,4,fresh,"Pool reaction","mm_001,mm_002"
```

## Field Reference

| Field | Required | Format | Example |
|-------|----------|--------|---------|
| id | Yes | `mm_NNN` | `mm_065` |
| timestamp_actual | Yes | `YYYY-MM-DD` | `2024-12-29` |
| timestamp_confidence | Yes | `exact\|month\|quarter\|fuzzy` | `exact` |
| source_type | Yes | `journal\|recall\|artifact\|external` | `journal` |
| source_date | Yes | `YYYY-MM-DD` | `2025-12-29` |
| raw | Yes | Quoted if contains commas | `"Memory here"` |
| layers | Yes | Pipe-separated | `work\|self\|relational` |
| tags | Yes | Comma-separated, quoted | `"tag1,tag2,tag3"` |
| toxicity | Yes | `0-5` | `3` |
| nutrient_density | Yes | `0-5` | `4` |
| decay_state | Yes | `fresh\|composting\|inert` | `fresh` |
| pool_reaction | No | Quoted, nullable | `"Interpretation"` |
| linked_matter | No | Comma-separated IDs | `"mm_001,mm_002"` |

## Validation Rules

- **ID:** Must be unique, use next available number
- **Dates:** Must be valid YYYY-MM-DD format
- **Toxicity/Nutrient:** Must be 0-5 integer
- **Layers:** At least one, pipe-separated
- **Tags:** At least one, comma-separated
- **Quotes:** Use quotes around fields with commas

## Common Patterns

### Single Memory
```bash
python pool.py feed \
  --timestamp "2024-12-20" \
  --source journal \
  --raw "Had coffee with Sarah, talked about burnout" \
  --layers "work|relational" \
  --tags "sarah,burnout,coffee" \
  --toxicity 2 \
  --nutrient 4
```

### Recalled Memory (Fuzzy Date)
```bash
python pool.py feed \
  --timestamp "2024-08-01" \
  --confidence month \
  --source recall \
  --raw "Summer concert, felt disconnected" \
  --layers "self|environmental" \
  --tags "concert,dissociation,summer" \
  --toxicity 3 \
  --nutrient 2
```

### Linked Memories
```bash
# First memory
python pool.py feed --timestamp "2024-12-15" --source journal \
  --raw "Conflict with a friend" --layers "relational" \
  --tags "friendship,conflict" --toxicity 4 --nutrient 2

# Second memory (linked to first)
python pool.py feed --timestamp "2024-12-16" --source journal \
  --raw "Friend apologized, we reconciled" --layers "relational" \
  --tags "friendship,reconciliation" --toxicity 1 --nutrient 5 \
  --linked "mm_065"
```

## Bulk Import from Claude

When Claude outputs CSV data:

```
1. Copy the CSV output (without code blocks)
2. Go to http://localhost:5173/import
3. Paste into text area
4. Click "Parse CSV"
5. Review preview for errors
6. Fix any validation issues
7. Click "Import N entries"
```

## After Feeding

- Frontend will auto-refresh on next page load
- Run `tend` to verify data integrity
- Check `/visualize` to see new patterns
- Run `observe` to update pool state

## Troubleshooting

**"ID already exists"**
- Check last ID in CSV
- Use next sequential number

**"Invalid date format"**
- Use YYYY-MM-DD format
- No spaces or other formats

**"Toxicity out of range"**
- Must be 0, 1, 2, 3, 4, or 5
- Not negative, not > 5

**"CSV parsing error"**
- Check for unescaped quotes in content
- Ensure commas in content are within quotes
- Verify all required fields present

## Related Commands

- `tend` - Check system health
- `harvest` - Create synthesis from matter
- `query` - Search existing matter

