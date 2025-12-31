# Pool States — Complete Guide

## What Are Pool States?

**Pool states are health snapshots of your memory pool taken at specific points in time.** They're like regular check-ups that analyze all your memories to determine the overall health and condition of your pool.

Think of it this way:
- Your **memories** are the raw material in the pool
- **Pool states** are periodic observations that tell you how the pool is doing
- Each snapshot captures the pool's health, what it's processing, and any issues detected

## Why Do Pool States Exist?

Pool states serve several critical purposes:

### 1. **Track Pool Evolution Over Time**
- See how your pool health changes as you add memories
- Understand if you're processing trauma effectively or accumulating toxicity
- Watch your pool grow from dissociated → stressed → thriving

### 2. **Detect Patterns and Issues**
- **Timeline gaps**: Identify periods where you have no memories (blind spots)
- **Layer imbalances**: See if you're over-focused on one life domain (e.g., too much work, not enough self)
- **Toxicity concentrations**: Detect when you're accumulating too many painful memories without processing them

### 3. **Enable Machine Learning Predictions**
- ML models need **temporal diversity** in pool states to predict future health
- Your current limitation: 56 snapshots all from Dec 30-31, 2025
- **Solution**: Create snapshots regularly over time (weekly, monthly) to build temporal history

### 4. **Monitor Your Healing Journey**
- Track how pool health improves as you process difficult memories
- See when distress signals appear and resolve
- Understand the relationship between memory toxicity and pool health

## How Pool States Work

### Automatic Analysis

When you create a pool state snapshot (via `observe` command or "Create Snapshot" button), the system:

1. **Analyzes all memories** in `memory_matter.csv`
2. **Calculates metrics**:
   - Average toxicity across all memories
   - Average nutrient density
   - Distribution across life layers
   - Timeline coverage and gaps
3. **Determines health status** based on toxicity/nutrient balance
4. **Detects distress signals** (gaps, imbalances, contamination)
5. **Saves snapshot** to `pool_states.csv`

### Health Status Determination

```python
if avg_toxicity > 4:
    health = "traumatized"  # Too much pain
elif avg_toxicity > 3:
    health = "stressed"     # Moderate difficulty
elif avg_nutrient > 3.5:
    health = "thriving"     # High insight density
else:
    health = "stressed"     # Default cautious state
```

### Distress Signal Detection

**Timeline Gaps:**
- Scans all memory dates chronologically
- Flags any gap > 30 days between consecutive memories
- Shows the 3 largest gaps

**Layer Imbalances:**
- Counts memories in each life layer (work, self, relational, environmental, financial)
- Flags if max layer has 3× more entries than min layer
- Example: `{'self': 756, 'relational': 588, 'financial': 23}` shows financial neglect

**High Toxicity Concentration:**
- Counts memories with toxicity ≥ 4
- Flags if > 30% of total memories are highly toxic
- Indicates unprocessed trauma accumulation

## Your Current Pool State Data

From your `pool_states.csv`:

```
Total Snapshots: 56
Date Range: Dec 30-31, 2025 (all recent)
Current Health: thriving
Current Matter Count: 1027 memories
```

**Key Observations:**

1. **Temporal Limitation**: All 56 snapshots are from 2 days
   - This limits ML prediction capabilities
   - Models need snapshots spread across weeks/months/years

2. **Detected Distress Signals**:
   - Timeline gaps: 2002-2003 (516 days), 2020-2023 (1037 days)
   - Layer imbalance: self (756) vs financial (23) — 33× difference!

3. **Pool is Thriving**: Despite gaps, your pool shows:
   - High nutrient density (657 high-nutrient entries)
   - Active processing of recent memories
   - No contamination detected

## How to Use Pool States

### Creating Snapshots

**Web App (Easiest):**
1. Go to **Observe** page (home)
2. Click **"🔍 Create Snapshot"** button
3. Success message appears
4. View history by clicking **"📊 View History"** or navigating to **History** in sidebar

**CLI:**
```bash
python pool.py observe
```

**When to Create Snapshots:**
- After importing a batch of memories
- Weekly/monthly for temporal tracking
- Before/after processing difficult memories
- When you want to check pool health

### Viewing Pool State History

**Web App — History Page:**
- Navigate to **History** (📊) in sidebar
- See interactive visualizations:
  - **Health Over Time**: Line chart showing health evolution
  - **Matter Count Growth**: Area chart of memory accumulation
  - **Health Distribution**: Pie chart of time spent in each health state
  - **Distress Signals**: Timeline of detected issues
- Browse detailed table with expandable distress signals

**CLI:**
```bash
# View CSV directly
cat data/pool_states.csv

# Or use any CSV viewer
open data/pool_states.csv  # macOS
```

### Interpreting Your Pool States

**Health Status:**
- **Thriving** ✅: You're processing memories well, high insight extraction
- **Stressed** ⚠️: Moderate difficulty, watch for toxicity buildup
- **Traumatized** 🔴: High toxicity, need to process painful memories
- **Dissociated** ⚫: Empty pool or severe disconnection

**Distress Signals:**
- **Timeline gaps**: Add memories from missing periods to fill blind spots
- **Layer imbalances**: Feed memories from underrepresented life domains
- **High toxicity**: Create synthesis outputs to process painful memories

**Active Synthesis:**
- Shows what the pool is currently metabolizing
- High-nutrient entries (≥4) from past 7 days
- Indicates active integration vs. stagnation

## Building Temporal Diversity (Solving Your ML Limitation)

Your current challenge: All pool states are from Dec 30-31, 2025.

**Solution Strategy:**

### Option 1: Generate Historical Snapshots (Recommended)
Create a script to simulate pool states at different points in time:

```python
# Example: Generate snapshots for each month of 2024
import pandas as pd
from datetime import date, timedelta
from operations import observe_pool

# This would require modifying observe_pool to accept a "as_of_date" parameter
# Then you could create snapshots showing what the pool looked like at different times
```

### Option 2: Regular Ongoing Snapshots
- Create a snapshot weekly going forward
- In 3 months, you'll have 12 snapshots across time
- In 1 year, you'll have 52 snapshots with good temporal diversity

### Option 3: Automated Snapshot Creation
Add a cron job or scheduled task:

```bash
# Run weekly on Sundays at 10am
0 10 * * 0 cd /path/to/memory-pool && python pool.py observe
```

## Advanced: Pool States for ML Predictions

Once you have temporal diversity in pool states, you can:

### Train Health Prediction Model
```bash
python pool.py train --target pool_health
```

This trains a model to predict future pool health based on:
- Recent memory patterns (toxicity, nutrients, layers)
- Historical pool state transitions
- Timeline gaps and distress signals

### Predict Future Health
```bash
python pool.py predict health --days-back 14
```

Analyzes last 14 days of memories and predicts next week's pool health.

**Requirements:**
- Pool states spread across multiple weeks/months
- Variety of health states (not all "thriving")
- Sufficient memory matter with diverse characteristics

## Visualizations Explained

### Health Over Time (Line Chart)
- **X-axis**: Snapshot dates
- **Y-axis**: Health status (dissociated → traumatized → stressed → thriving)
- **Points**: Colored by health status
- **Line**: Shows health trajectory

**What to Look For:**
- Upward trend = healing/improvement
- Downward trend = accumulating toxicity
- Flat line = stable state (could be good or concerning)

### Matter Count Growth (Area Chart)
- **X-axis**: Snapshot dates
- **Y-axis**: Total memory count
- **Area**: Filled to show accumulation

**What to Look For:**
- Steep growth = active memory feeding
- Flat periods = no new memories added
- Sudden jumps = batch imports

### Health Distribution (Pie Chart)
- Shows % of time spent in each health state
- Helps identify your "baseline" health

**Ideal Distribution:**
- Mostly thriving (60-80%)
- Some stressed (20-30%)
- Minimal traumatized/dissociated

### Distress Signals Timeline
- Shows when specific issues were detected
- Tracks timeline gaps, layer imbalances, high toxicity

**What to Look For:**
- Persistent signals = unresolved issues
- Resolved signals = successful processing
- New signals = emerging patterns

## Best Practices

### 1. Regular Snapshots
- Create snapshots weekly or after significant memory imports
- Build temporal history for ML capabilities

### 2. Monitor Distress Signals
- Address timeline gaps by adding memories from missing periods
- Balance layers by feeding underrepresented life domains
- Process high toxicity by creating synthesis outputs

### 3. Track Your Healing
- Compare snapshots before/after processing difficult memories
- Watch health status improve as you synthesize insights
- Celebrate progress from stressed → thriving

### 4. Use for Self-Awareness
- Pool states reveal blind spots (timeline gaps)
- Layer imbalances show life focus areas
- Toxicity patterns indicate unprocessed trauma

## Common Questions

**Q: How often should I create pool state snapshots?**
A: Weekly is ideal for building temporal diversity. After major imports, create an immediate snapshot.

**Q: Why are all my snapshots "thriving"?**
A: You have high nutrient density and low toxicity. This is good! But it may limit ML model training (models need variety).

**Q: What's the difference between pool states and pool stats?**
A: 
- **Pool states**: Time-series snapshots saved to CSV, track evolution
- **Pool stats**: Current aggregate statistics (not saved historically)

**Q: Can I delete old pool state snapshots?**
A: Yes, edit `data/pool_states.csv`. But keep them for temporal diversity and ML training.

**Q: How do I fix timeline gaps?**
A: Add memories from the missing time periods. Use `recall` or `fiction` source type for reconstructed memories.

**Q: What if my pool is always "traumatized"?**
A: 
1. Create synthesis outputs to process painful memories
2. Add more high-nutrient memories (insights, growth moments)
3. Consider if you're over-representing difficult experiences

## Summary

**Pool states are your pool's health report card.** They:
- Track evolution over time
- Detect patterns and issues
- Enable ML predictions (with temporal diversity)
- Guide your healing and processing journey

**Key Actions:**
1. ✅ Create snapshots regularly (weekly)
2. ✅ View history in the web app (History page)
3. ✅ Address distress signals (gaps, imbalances)
4. ✅ Build temporal diversity for ML capabilities

**Your Next Steps:**
1. Create a snapshot now (if you haven't recently)
2. View the History page to see your pool evolution
3. Set up weekly snapshot creation (manual or automated)
4. Address timeline gaps by adding memories from missing periods
5. Balance layers by feeding underrepresented life domains

---

**Remember**: Pool states are not just data—they're a mirror showing you your own patterns, blind spots, and healing journey. Use them with compassion and curiosity. 🌊

