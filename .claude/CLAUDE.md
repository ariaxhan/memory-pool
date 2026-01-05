# ● SYNTHESIS POOL | AI Coding Rules

## Ψ Core Identity
Memory archaeology system: memories as matter → pool processing → synthesis outputs.
CSV-native, local-first, privacy-focused.

## ●CRITICAL|Δ:design_rules
- NO EMOJIS anywhere
- DARK MODE ONLY (bioluminescent void theme)
- STYLE ALL FORM ELEMENTS (use design tokens)
- SCOPED STYLES always in `<style>` tags

## →RUN|commands
```bash
# Backend
cd api && python -m uvicorn main:app --reload --port 8000

# Frontend
cd frontend && npm run dev

# Type check
cd frontend && npm run check
```

## ●STACK|Γ:tech
| Layer | Tech |
|-------|------|
| Backend | FastAPI + Uvicorn (Python 3.11+) |
| Frontend | SvelteKit 2.49 + Svelte 5 (runes) + TypeScript |
| Data | CSV files in `/data/` |
| CLI | Click |

## ●SVELTE5|Π:patterns

### Component Structure
```svelte
<script lang="ts">
  // Props
  let { prop }: { prop: string } = $props();
  // State
  let count = $state(0);
  // Derived
  let doubled = $derived(count * 2);
</script>

<button onclick={() => count++}>{count}</button>

<style>
  button { background: var(--surface-1); }
</style>
```

### Rules
- `$state`, `$derived`, `$props` (NOT export let)
- `onclick` (NOT on:click)
- Stores: `$storeName` for reactive access
- Design tokens from `app.css`

## ●TOKENS|Ω:design_system
```
--void-0..5     (backgrounds, dark→light)
--glow-*        (amber, coral, cyan, teal, violet)
--text-*        (primary, secondary, muted, ghost)
--surface-*     (0-3)
--space-*       (1-16)
--border-*      (subtle, visible)
```

## ●DATA|Δ:schema

### memory_matter.csv
`id, timestamp_actual, timestamp_confidence, source_type, source_date, raw, layers, tags, toxicity, nutrient_density, decay_state, pool_reaction, linked_matter`

### synthesis_outputs.csv
`id, type, derived_from, concentration, label, description, application, harvest_date`

### pool_states.csv
`snapshot_date, health, matter_count, active_synthesis, distress_signals, contamination`

## →STRUCTURE|dirs
```
/api/           FastAPI backend
/frontend/      SvelteKit app
/data/          CSV storage (gitignored)
/docs/          Documentation
/.pool/         Governance docs
/.cursor/commands/  AI commands (plan/execute/debug/review)
```

## ●WORKFLOW|→:tasks

### New API Endpoint
1. Add route in `api/routes/*.py`
2. Pydantic models for validation
3. Test at `/docs`

### New Component
1. Create in `src/lib/components/[feature]/`
2. Svelte 5 runes
3. Scoped styles with tokens
4. Connect to stores
5. `npm run check`

### Schema Change
1. Update `docs/SCHEMA.md`
2. Update `models.py`
3. Update TypeScript types
4. Update CSV files

## ●COMMANDS|→:ai_coding
| Command | Purpose |
|---------|---------|
| /plan | Design before coding |
| /execute | Build features |
| /debug | Fix issues |
| /review | Validate changes |

## ●AVOID|⊗:antipatterns
- Raw color values (use tokens)
- `on:click` (use onclick)
- `export let` (use $props)
- Unstyled form elements
- Light theme colors
- Emojis in UI
- Console.log in commits
