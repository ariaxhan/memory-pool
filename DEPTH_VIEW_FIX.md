# Depth View Text Layout Fix

## Problem
The depth text fragment view had overlapping text where fragments were positioned randomly without considering their width, causing them to render on top of each other.

## Solution
Implemented a **document-flow layout** that matches your original vision:

```
┌─────────────────────────────────────────────────────────────┐
│                                                             │
│  the time I told her  ░░░  that summer when  ░░░ I remember │
│  ░░░ feeling lost in the ░░░ conversation with mom ░░░ why  │
│  did I ░░░ always the same pattern ░░░ fear of ░░░ she said │
│  ░░░░░░░░░░ I felt so ░░░░░░░░░░ never again ░░░░░░░░░░░░░░ │
│  work keeps ░░░ boundary ░░░ the weight of ░░░ I wish I had │
│  ░░░░░░░ that night ░░░░░░░ it wasn't my fault ░░░░░░░░░░░░ │
│  ░░░ Sarah ░░░░░░░░ childhood ░░░░░░░░ pattern ░░░░░░░░ why │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### Key Changes

#### 1. Document-Flow Positioning (`DepthView.svelte`)
- **Before**: Random hash-based positioning with no spacing consideration
- **After**: Text flows left-to-right, top-to-bottom like a redacted document
- Fragments have variable gaps (60-200px) filled with noise
- Automatic line wrapping when reaching right margin
- Small vertical jitter for organic feel

```typescript
// Document-style layout parameters
const LINE_HEIGHT = 32;
const LEFT_MARGIN = 80;
const RIGHT_MARGIN = 80;
const MIN_GAP = 60;  // Minimum gap between fragments (for noise)
const MAX_GAP = 200; // Maximum gap (more noise)
```

#### 2. Adaptive Fragment Length (`Fragment.svelte`)
- Shows more text (80 chars) when nearby or selected
- Shows less text (50 chars) when distant
- Creates natural reading experience as you explore

### The Aesthetic

**REDACTED DOCUMENTS. STATIC. FOUND POETRY.**

- **Memories** = readable fragments in a sea of noise
- **Bacteria** = ░▒▓ noise that processes (redacts, reveals)
- **Hover** = fragment becomes more readable
- **Click** = memory surfaces fully
- **Dense areas** = lots of memories on that topic
- **Clear areas** = sparse memories
- **Search** = illuminates matching fragments

### How It Works

1. **Sorting**: Memories sorted by hash for deterministic layout
2. **Flow**: Each fragment placed left-to-right with gaps
3. **Wrapping**: When line is full, wrap to next line
4. **Noise**: Gaps between fragments filled by NoiseField bacteria
5. **Interaction**: Mouse proximity reveals more text, clears noise

### Visual Hierarchy

```
Dimmed (far):     rgba(58, 58, 58, 0.4)    ░░░ barely visible ░░░
Nearby:           rgba(160, 154, 140, 0.8)  clear text fragments
Hover:            rgba(228, 224, 214, 0.9)  fully readable
Selected:         cyan glow                  highlighted
Highlighted:      amber glow                 search results
```

### Toxicity Coloring

- **High toxicity**: Red tint `rgba(232, 90, 90, ...)`
- **Medium toxicity**: Amber tint `rgba(230, 169, 89, ...)`
- **Low toxicity**: Default gray

## Testing

To see the changes:
1. Start the dev server: `cd frontend && npm run dev`
2. Navigate to the app
3. Press `D` to enter Depth view
4. Observe text flowing like a redacted document
5. Move mouse to reveal fragments
6. Scroll to explore the pool

## Next Steps (Optional Enhancements)

1. **Clustering**: Group related memories closer together
2. **Topic density**: Make dense areas visually distinct
3. **Synthesis emergence**: Show outputs forming from fragments
4. **Bacteria behavior**: Make noise more reactive to fragment content

