# harvest — Create Synthesis

Extract synthesis outputs from memory matter - insights, patterns, resolutions.

## What This Does

Creates synthesis outputs by combining related memory matter into actionable insights.

## Usage

### Method 1: Frontend (Recommended)

```
1. Navigate to http://localhost:5173/matter
2. Select multiple matter entries (checkboxes)
3. Click "Synthesize" button or go to /synthesize
4. Click "Harvest from N selected"
5. Follow the 3-step modal:
   - Step 1: Choose type (medicine/material/fuel/toxin/unknown)
   - Step 2: Fill label, description, application
   - Step 3: Set concentration (1-5), review summary
6. Click "Harvest"
7. Watch bloom animation ✨
```

### Method 2: Backend CLI

```bash
cd /path/to/memory-pool

python pool.py harvest \
  --type medicine \
  --from "mm_001,mm_002,mm_003" \
  --concentration 4 \
  --label "Pattern Recognition: Rescue Dynamic" \
  --description "Tendency to enter relationships where I play rescuer, then feel trapped" \
  --application "Recognize pattern early, set boundaries, choose differently"
```

## Synthesis Types

### Medicine (Healing)
**Purpose:** Insights that heal, resolve, or provide relief

**Examples:**
- "Recognizing my worth isn't tied to productivity"
- "Understanding my dissociation triggers"
- "Accepting that some relationships end naturally"

**When to use:**
- Processing trauma
- Finding resolution
- Emotional healing
- Self-compassion insights

### Material (Building Blocks)
**Purpose:** Foundational insights for future work

**Examples:**
- "My values hierarchy: autonomy > stability > novelty"
- "Communication patterns that work for me"
- "Boundaries I need in relationships"

**When to use:**
- Defining personal frameworks
- Extracting principles
- Building self-knowledge
- Creating guidelines

### Fuel (Energy/Motivation)
**Purpose:** Insights that energize and motivate

**Examples:**
- "Remembering why I started this project"
- "Recognizing my creative capacity"
- "Celebrating small wins builds momentum"

**When to use:**
- Feeling stuck or depleted
- Need motivation
- Celebrating progress
- Reconnecting with purpose

### Toxin (Warnings)
**Purpose:** Patterns to avoid, red flags, learned dangers

**Examples:**
- "People who love-bomb then disappear"
- "Overcommitting leads to burnout"
- "Ignoring my needs creates resentment"

**When to use:**
- Identifying harmful patterns
- Setting boundaries
- Recognizing red flags
- Preventing repetition

### Unknown
**Purpose:** Unclear significance, needs more time

**Examples:**
- "Something about this interaction felt off"
- "Pattern emerging but not clear yet"
- "Holding this for future understanding"

**When to use:**
- Uncertain about meaning
- Too early to categorize
- Placeholder for future insight
- Ambiguous patterns

## Concentration Levels

**1 - Subtle:** Faint pattern, low confidence, needs more data
**2 - Emerging:** Pattern visible, somewhat reliable
**3 - Moderate:** Clear pattern, good confidence
**4 - Strong:** Very clear pattern, high confidence
**5 - Potent:** Undeniable pattern, absolute certainty

## Selection Strategy

### Good Source Matter
- Related by theme, person, or pattern
- Span enough time to show pattern
- Different perspectives on same issue
- High nutrient density preferred
- Mix of toxicity levels shows complexity

### Poor Source Matter
- Unrelated random entries
- Too similar (no pattern, just repetition)
- All from same day (no time perspective)
- Missing context

## Example Synthesis Workflows

### Pattern Recognition
```
1. Query matter by tag: a specific person's name
2. Select all entries (shows pattern over time)
3. Harvest as TOXIN
4. Label: "Relationship Pattern: Idealization then Distance"
5. Description: "Cycle of intense connection followed by sudden absence"
6. Application: "Recognize pattern early, protect heart, set boundaries"
7. Concentration: 5 (very clear pattern)
```

### Healing Insight
```
1. Browse matter, select entries about self-worth
2. Harvest as MEDICINE
3. Label: "Worth Beyond Productivity"
4. Description: "My value isn't determined by output or usefulness"
5. Application: "Rest without guilt, be without doing"
6. Concentration: 3 (working on internalizing)
```

### Building Framework
```
1. Select entries about successful relationships
2. Harvest as MATERIAL
3. Label: "Healthy Relationship Markers"
4. Description: "Consistent presence, mutual respect, clear communication"
5. Application: "Use as template for evaluating new connections"
6. Concentration: 4 (clear from evidence)
```

## After Harvesting

**Synthesis appears in:**
- `/synthesize` page (filterable by type)
- Linked from source matter in detail view
- Synthesis graph visualization
- Export as CSV

**Next steps:**
- Review regularly (weekly/monthly)
- Update concentration as confidence changes
- Create new synthesis as understanding deepens
- Link related synthesis outputs

## Quality Guidelines

### Good Synthesis
- Specific and actionable
- Grounded in actual matter
- Clear application
- Appropriate concentration
- Meaningful label

### Poor Synthesis
- Vague or generic
- Not supported by sources
- No clear application
- Overconfident concentration
- Unclear label

## Synthesis Maintenance

### Review Schedule
- **Weekly:** Check recent synthesis, adjust concentration
- **Monthly:** Review all synthesis, update as needed
- **Quarterly:** Archive or delete outdated synthesis

### When to Update
- New matter provides more evidence
- Pattern becomes clearer (increase concentration)
- Pattern less clear than thought (decrease concentration)
- Application changes
- Type was wrong

### When to Delete
- Pattern disproven by new evidence
- No longer relevant
- Merged into better synthesis
- Was premature/incorrect

## Related Commands

- `feed` - Add matter to synthesize from
- `query` - Find related matter
- `record` - Document synthesis insights

