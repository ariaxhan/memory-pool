# POOL_MEMORY — Decisions & Context

## Architectural Decisions

### 2025-12-29 - Decision: CSV-Native Data Storage
**Context:** Needed persistent data storage for personal memory pool

**Options Considered:**
- A: SQLite database
  - Pros: Structured queries, relationships, transactions
  - Cons: Overkill for personal use, harder to inspect/edit
- B: JSON files
  - Pros: Human-readable, easy to parse
  - Cons: No standard for tabular data, harder to edit
- C: CSV files
  - Pros: Universal format, Excel-compatible, git-friendly, human-readable
  - Cons: No relationships, limited types, parsing complexity

**Chosen:** Option C - CSV files

**Rationale:**
- Personal use case doesn't need database complexity
- CSV is universal and will outlast any specific tool
- Easy to backup, version control, and migrate
- Can be opened in any text editor or spreadsheet
- Git diffs show actual changes
- No lock-in to specific database system
- Pandas makes CSV operations easy in Python

**Implications:**
- All data operations go through pandas read_csv/to_csv
- Relationships stored as comma-separated IDs (soft references)
- No foreign key constraints (manual integrity)
- Schema documented in MEMBRANE.md
- Backend is stateless (reads CSV each request)
- Frontend validates on import

---

### 2025-12-29 - Decision: Single Data Directory
**Context:** Had confusion with multiple data directories

**Options Considered:**
- A: Separate `/api/data/` for backend, `/data/` for exports
- B: Single `/data/` at project root
- C: Use `/api/data/` for everything

**Chosen:** Option B - Single `/data/` at project root

**Rationale:**
- Simpler mental model (one source of truth)
- Easier backups (one location)
- Frontend and backend share same data
- Less confusion about which is authoritative
- Cleaner project structure

**Implications:**
- All code must use absolute paths to `/data/`
- Both servers must have access to same directory
- Backups only need to cover one location
- Documentation emphasizes this structure
- No auto-generation of data directories

---

### 2025-12-29 - Decision: Svelte 5 with Runes
**Context:** Needed modern reactive framework for frontend

**Options Considered:**
- A: React with hooks
  - Pros: Popular, many resources, large ecosystem
  - Cons: Verbose, requires more boilerplate
- B: Vue 3 with Composition API
  - Pros: Progressive, good docs, flexible
  - Cons: Less performant than Svelte
- C: Svelte 5 with runes
  - Pros: Minimal boilerplate, true reactivity, fast, small bundle
  - Cons: Smaller ecosystem, newer (runes just released)

**Chosen:** Option C - Svelte 5 with runes

**Rationale:**
- Cleanest syntax for reactive state
- No virtual DOM overhead
- Smallest bundle size
- Runes ($state, $derived, $effect) are intuitive
- SvelteKit provides full framework
- Perfect for personal projects (don't need huge ecosystem)
- Fast development velocity

**Implications:**
- Use runes consistently ($state not let)
- Follow Svelte 5 patterns
- SvelteKit handles routing
- Vite for build tool
- TypeScript for type safety

---

### 2025-12-29 - Decision: Plotly.js for Visualizations
**Context:** Needed interactive charts for data visualization

**Options Considered:**
- A: D3.js
  - Pros: Maximum flexibility, powerful
  - Cons: Steep learning curve, verbose
- B: Chart.js
  - Pros: Simple, good for basic charts
  - Cons: Limited interactivity, fewer chart types
- C: Plotly.js
  - Pros: Interactive by default, many chart types, good docs
  - Cons: Larger bundle, opinionated styling

**Chosen:** Option C - Plotly.js

**Rationale:**
- Interactive out of the box (hover, zoom, pan)
- Wide variety of chart types (scatter, heatmap, network)
- Good documentation and examples
- Works well with Svelte
- Can style to match aesthetic
- Backend can also use plotly (Python) for consistency

**Implications:**
- Use plotly.js-dist-min for smaller bundle
- Style with transparent backgrounds and custom colors
- Disable mode bar for cleaner look
- Make all charts responsive
- Use consistent layout across charts

---

### 2025-12-29 - Decision: No Authentication
**Context:** Considered whether to add user authentication

**Options Considered:**
- A: Add authentication (JWT, sessions, etc.)
- B: No authentication (local-only use)

**Chosen:** Option B - No authentication

**Rationale:**
- Personal use case (single user)
- Runs locally (localhost only)
- No sensitive data exposure risk
- Simpler architecture
- Faster development
- Can add later if needed

**Implications:**
- Backend has no user concept
- No session management
- No access control
- If deploying publicly, MUST add auth
- For now, keep on localhost only

---

## Patterns

### Svelte Component Pattern
**When to use:** Creating any UI component

**Structure:**
```svelte
<script lang="ts">
  // Imports
  import { onMount } from 'svelte';
  import type { SomeType } from '$lib/stores/types';
  
  // Props
  export let data: SomeType;
  export let onAction: (id: string) => void = () => {};
  
  // State
  let localState = $state(initialValue);
  
  // Derived
  let computed = $derived(localState * 2);
  
  // Effects
  $effect(() => {
    // Side effects
  });
  
  // Event handlers
  function handleClick() {
    onAction(data.id);
  }
</script>

<div class="component">
  <h3>{data.title}</h3>
  <button onclick={handleClick}>Action</button>
</div>

<style>
  .component {
    background: var(--void-depth-2);
    color: var(--text-primary);
    padding: var(--space-md);
    border-radius: var(--radius-md);
  }
</style>
```

**Key points:**
- Use runes for reactivity
- Props with defaults
- TypeScript types
- CSS custom properties
- Event handlers as props

---

### Store Pattern
**When to use:** Managing shared state

**Structure:**
```typescript
import { writable, derived } from 'svelte/store';
import * as api from '$lib/api/client';

export const data = writable<Type[]>([]);
export const loading = writable(false);
export const error = writable<string | null>(null);

export const actions = {
  async fetch() {
    loading.set(true);
    error.set(null);
    try {
      const result = await api.getData();
      data.set(result);
    } catch (e) {
      error.set(e.message);
    } finally {
      loading.set(false);
    }
  }
};
```

**Key points:**
- Separate stores for data, loading, error
- Actions object for operations
- Async/await with try/catch
- Always set loading states

---

### API Endpoint Pattern
**When to use:** Creating backend endpoints

**Structure:**
```python
@router.get("/api/resource")
async def get_resource(
    filter_param: Optional[str] = None,
    limit: int = 100
):
    """Get resources with optional filtering."""
    try:
        df = pd.read_csv(CSV_PATH)
        
        # Apply filters
        if filter_param:
            df = df[df['field'] == filter_param]
        
        # Limit results
        df = df.head(limit)
        
        # Convert to dict
        return df.to_dict('records')
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

**Key points:**
- Type hints for parameters
- Optional parameters with defaults
- Try/except for error handling
- Return dict for JSON serialization
- HTTPException for errors

---

### CSV Validation Pattern
**When to use:** Importing CSV data

**Steps:**
1. Parse CSV into objects
2. Validate each row against schema
3. Collect all errors (don't fail on first)
4. Show preview with error highlighting
5. Allow user to fix and retry
6. Only import if all valid

**Key points:**
- Validate before importing
- Show all errors at once
- Allow fixing without re-upload
- Highlight problematic rows/cells
- Clear error messages

---

## Context

### Bioluminescent Void Aesthetic
**Background:** Design system inspired by deep ocean bioluminescence

**Characteristics:**
- Dark backgrounds (void depths)
- Glowing accents (bioluminescence)
- Organic animations (breathing, ripple)
- Subtle motion (slow, smooth)
- High contrast for readability
- Mysterious but inviting

**Colors:**
- Void: Blacks and deep blues (#000000 → #1a2332)
- Bio: Cyan, teal, amber, coral (bright, saturated)
- Text: Light grays (#e0e6ed → #5a6575)
- Toxicity: Red to yellow gradient
- Nutrient: Blue to green gradient

**Motion:**
- Breathing: 4s ease-in-out infinite
- Ripple: Expanding circles on interaction
- Sonar: Pulsing ring for loading
- Bloom: Burst animation for success

**Typography:**
- System fonts for performance
- Clear hierarchy
- Generous line height
- Monospace for data/IDs

---

### Memory Matter Philosophy
**Background:** Personal data archaeology approach

**Principles:**
- Memories are matter (physical, tangible)
- Pool is living system (observes, reacts)
- Synthesis is extraction (not creation)
- Toxicity is neutral (not good/bad)
- Decay is natural (not failure)
- Patterns emerge (not imposed)

**Metaphors:**
- Feed: Adding matter to pool
- Observe: Checking pool state
- Harvest: Extracting synthesis
- Layers: Life dimensions
- Toxicity: Emotional intensity
- Nutrient: Growth potential
- Decay: Processing state

---

### Future Considerations

**Potential Enhancements:**
- Multi-user support (would need auth)
- Real-time collaboration (would need WebSockets)
- Mobile apps (would need API-only mode)
- AI-assisted synthesis (would need LLM integration)
- Advanced analytics (would need more compute)
- Cloud sync (would need backend hosting)

**Constraints to Remember:**
- CSV-native (don't break this)
- Personal use (don't over-engineer)
- Local-first (offline capable)
- Privacy-focused (no tracking)
- Long-term viable (simple, standard formats)

---

## Last Updated
2025-12-29 - Initial pool memory with key decisions







