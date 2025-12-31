# Pool States — Quick Reference

## What They Are
**Health snapshots of your memory pool at specific points in time.**

## What They Track
1. **Health Status**: thriving | stressed | traumatized | dissociated
2. **Matter Count**: Total memories in pool
3. **Active Synthesis**: What's being processed (high-nutrient entries from past 7 days)
4. **Distress Signals**: Timeline gaps, layer imbalances, high toxicity
5. **Contamination**: Quality concerns (avg toxicity > 3.5 or avg nutrient < 2)

## How to Create Them

### Web App
- Click **"🔍 Create Snapshot"** on Observe page
- Or go to **History** page → **"🔍 Create Snapshot"**

### CLI
```bash
python pool.py observe
```

## How to View History

### Web App
- Navigate to **History** (📊) in sidebar
- See interactive charts:
  - Health over time (line chart)
  - Matter count growth (area chart)
  - Health distribution (pie chart)
  - Distress signals timeline
- Browse detailed table with expandable signals

### CLI
```bash
cat data/pool_states.csv
```

## Your Current Situation

**Problem**: All 56 pool states are from Dec 30-31, 2025
- Limits ML prediction capabilities
- Models need temporal diversity (snapshots across weeks/months)

**Solution Options**:

### 1. Generate Historical States (Immediate)
```bash
# Generate monthly snapshots for 2024-2025
python generate_historical_states.py --start 2024-01-01 --end 2025-12-31 --frequency monthly

# Preview first
python generate_historical_states.py --start 2024-01-01 --end 2025-12-31 --frequency monthly --dry-run
```

### 2. Create Regular Snapshots (Ongoing)
- Weekly: Create snapshot every Sunday
- After imports: Create snapshot after adding memories
- Automated: Set up cron job for weekly snapshots

## Health Status Guide

| Status | Meaning | Trigger |
|--------|---------|---------|
| **thriving** | High insight extraction, low pain | avg_nutrient > 3.5 |
| **stressed** | Moderate difficulty | avg_toxicity > 3 |
| **traumatized** | High unprocessed pain | avg_toxicity > 4 |
| **dissociated** | Empty or severe issues | matter_count = 0 |

## Distress Signals Explained

### Timeline Gaps
- **What**: Periods > 30 days with no memories
- **Why it matters**: Blind spots in your history
- **How to fix**: Add memories from missing periods (use `recall` or `fiction` source)

### Layer Imbalances
- **What**: One life domain has 3× more entries than others
- **Example**: `{'self': 756, 'financial': 23}` = 33× difference
- **Why it matters**: Shows life focus imbalance
- **How to fix**: Feed memories from underrepresented layers

### High Toxicity Concentration
- **What**: > 30% of memories have toxicity ≥ 4
- **Why it matters**: Unprocessed trauma accumulation
- **How to fix**: Create synthesis outputs to process painful memories

## Quick Actions

### Right Now
```bash
# 1. Create a snapshot
python pool.py observe

# 2. View it in the web app
cd frontend && npm run dev
# Navigate to History page
```

### This Week
```bash
# Generate historical states for temporal diversity
python generate_historical_states.py --start 2024-01-01 --end 2025-12-31 --frequency monthly

# View the results
cd frontend && npm run dev
# Check History page for new timeline
```

### Ongoing
- Create snapshot weekly (every Sunday)
- Monitor distress signals
- Address timeline gaps and layer imbalances
- Track health evolution

## For ML Predictions

Once you have temporal diversity (snapshots across time):

```bash
# Train health prediction model
python pool.py train --target pool_health

# Predict future health
python pool.py predict health --days-back 14
```

**Requirements**:
- Pool states spread across weeks/months (not all same date)
- Variety of health states (not all "thriving")
- Sufficient memory matter with diverse characteristics

## Key Files

- **Data**: `data/pool_states.csv`
- **Guide**: `POOL_STATES_GUIDE.md` (comprehensive explanation)
- **Script**: `generate_historical_states.py` (create historical snapshots)
- **Web UI**: History page (📊 in sidebar)

## Remember

Pool states are not just data—they're a mirror showing you:
- Your patterns and blind spots
- Your healing journey
- Your life focus areas
- Your unprocessed trauma

Use them with compassion and curiosity. 🌊

