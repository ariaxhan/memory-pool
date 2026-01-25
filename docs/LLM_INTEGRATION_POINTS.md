# LLM Integration Points

Browser-side LLM classification using WebLLM for memory processing.

## Completed Integrations

### 1. TextIngest Auto-Classify (Batch)
**Location:** `src/lib/components/substrate/TextIngest.svelte`

- "Enable Auto-Naming" button initializes LLM engine
- "Auto-Classify All" button processes all entries
- Generates: name, toxicity, nutrient_density, tags, decay_state
- Progress indicator during classification

### 2. EntryCard Per-Entry Classify
**Location:** `src/lib/components/ingest/EntryCard.svelte`

- "AI" button in card header
- Classifies single entry on-demand
- Same classification output as batch

## Classification API

```typescript
import { llm } from '$lib/llm';

// Initialize (downloads ~400MB model first time)
await llm.initialize();

// Check status
llm.isReady      // boolean
llm.status       // 'idle' | 'downloading' | 'ready' | etc.

// Individual classifiers
await llm.classifyToxicity(rawText)      // -> 0-5
await llm.classifyNutrientDensity(rawText) // -> 0-5
await llm.suggestTags(rawText)           // -> "tag1, tag2, tag3"
await llm.suggestDecayState(rawText)     // -> "fresh" | "stable" | etc.
await llm.generateMemoryName(rawText)    // -> "Evocative Name"

// All-in-one (most efficient)
await llm.classifyAll(rawText) // -> {
//   toxicity: number,
//   nutrient_density: number,
//   tags: string,
//   decay_state: string,
//   name: string
// }
```

## Future Integration Points

### 3. MatterDetail Editor
**Location:** `src/lib/components/matter/MatterDetail.svelte`

Add "Re-classify" button to update existing matter with fresh LLM analysis.

### 4. CSV Import Pre-Processing
**Location:** `src/lib/components/substrate/CsvImport.svelte`

Enrich imported entries with missing classifications.

### 5. FilterBar Pattern Discovery
**Location:** `src/lib/components/matter/FilterBar.svelte`

LLM-assisted pattern matching and tag suggestions.

## Fallback Behavior

When LLM is unavailable (WebGPU not supported, not initialized):
- Keyword-based toxicity scoring
- Length/keyword-based nutrient scoring
- First significant words as name
- Default "stable" decay state
- Extracted keywords as tags

See `src/lib/llm/prompts.ts` for fallback implementations.
