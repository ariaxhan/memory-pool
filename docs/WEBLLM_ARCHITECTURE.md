# WebLLM Integration Architecture

Browser-side LLM integration for Memory Pool using WebLLM (@mlc-ai/web-llm).

---

## Overview

All LLM inference runs in the browser via WebGPU. No server required after initial model download.

### Use Cases

1. **Auto-naming memories** - Generate evocative 2-5 word names
2. **Pool reactions** - Generate pool's response to new memories
3. **Synthesis descriptions** - Create descriptions for synthesis outputs
4. **Oracle analysis** - Pattern analysis and insights

---

## Module Structure

```
src/lib/llm/
  index.ts              # Public API exports
  state.svelte.ts       # Reactive LLM state (Svelte 5 runes)
  engine.ts             # WebLLM engine wrapper
  worker.ts             # Web Worker entry point
  prompts.ts            # Prompt templates for each use case
  types.ts              # TypeScript interfaces
  capabilities.ts       # WebGPU detection and fallbacks
  cache.ts              # IndexedDB persistence helpers
```

---

## State Design (Svelte 5 Runes)

```typescript
// state.svelte.ts
type LLMStatus = 'idle' | 'loading' | 'downloading' | 'ready' | 'generating' | 'error' | 'unsupported';

export const llm = {
  get status(): LLMStatus,
  get downloadProgress(): number,
  get modelId(): string | null,
  get error(): string | null,
  get isReady(): boolean,
  get isGenerating(): boolean,
  get webgpuSupported(): boolean | null,

  // Actions
  async initialize(options?: InitOptions): Promise<void>,
  async generateMemoryName(rawText: string): Promise<string>,
  async generatePoolReaction(memory: MemoryMatter): Promise<string>,
  async generateSynthesisDescription(type: string, derivedFrom: string[]): Promise<string>,
  async analyzeForOracle(mode: OracleMode, context: OracleContext): Promise<string>,
  reset(): void,
};
```

---

## Model Selection

| Tier | Model | Size | Use Case |
|------|-------|------|----------|
| Minimal | SmolLM-360M-Instruct | ~400MB | Default, fast |
| Standard | Phi-3.5-mini-instruct | ~2GB | Better quality |
| Quality | Llama-3.2-1B-Instruct | ~1GB | Best quality |

**Recommended:** `SmolLM2-360M-Instruct-q4f16_1-MLC` for memory naming.

---

## Web Worker Strategy

All LLM operations run in a Web Worker to keep UI responsive.

### Message Protocol

```typescript
// Main thread -> Worker
{ type: 'init', payload: { modelId: string } }
{ type: 'generate', payload: { prompt: string, maxTokens: number, id: string } }
{ type: 'abort', payload: { id: string } }

// Worker -> Main thread
{ type: 'status', payload: LLMStatus }
{ type: 'progress', payload: { stage: string, progress: number } }
{ type: 'result', payload: { id: string, text: string } }
{ type: 'error', payload: { message: string, id?: string } }
```

---

## Prompt Templates

```typescript
// prompts.ts
export const PROMPTS = {
  memoryName: (raw: string) => `
You are naming a memory fragment for a personal archive.
Given this memory text, generate a short (2-5 words), evocative name.
Do not use emojis. Be poetic but concise.

Memory: "${raw.slice(0, 500)}"

Name:`.trim(),

  poolReaction: (memory: MemoryMatter) => `
You are the Pool - a sentient synthesis system processing memories.
React to this memory in 1-2 sentences from the Pool's perspective.
Consider toxicity (${memory.toxicity}/5) and nutrient density (${memory.nutrient_density}/5).
Speak as an ancient, wise entity. No emojis.

Memory: "${memory.raw.slice(0, 300)}"

Pool reaction:`.trim(),
};
```

---

## Fallback Behavior

When WebGPU is unavailable:

1. **Memory naming**: Keyword extraction + templates
2. **Pool reactions**: Pre-written templates based on toxicity/nutrient
3. **Synthesis**: Template-based generation
4. **Oracle**: Defer to backend API

---

## Component Usage

```svelte
<script lang="ts">
  import { llm } from '$lib/llm';

  let generatedName = $state('');

  async function handleCreateMemory(rawText: string) {
    if (llm.isReady) {
      generatedName = await llm.generateMemoryName(rawText);
    } else {
      generatedName = generateFallbackName(rawText);
    }
  }
</script>

{#if llm.status === 'downloading'}
  <progress value={llm.downloadProgress} max="100" />
{/if}
```

---

## Implementation Phases

### Phase 1: Core Infrastructure
- [ ] Create types.ts with interfaces
- [ ] Implement capabilities.ts for WebGPU detection
- [ ] Set up worker.ts skeleton

### Phase 2: Engine and State
- [ ] Implement engine.ts wrapper
- [ ] Create state.svelte.ts with Svelte 5 runes
- [ ] Wire up worker communication

### Phase 3: Prompts and Generation
- [ ] Define prompt templates
- [ ] Implement generation methods
- [ ] Add result caching

### Phase 4: UI Integration
- [ ] Create LLMLoadingIndicator component
- [ ] Integrate into TextIngest, MatterCard
- [ ] Add fallback paths

---

## Vite Configuration

```typescript
// vite.config.ts
export default defineConfig({
  plugins: [sveltekit()],
  worker: {
    format: 'es',
  },
  optimizeDeps: {
    exclude: ['@mlc-ai/web-llm'],
  },
});
```

---

## Key Integration Points

- `src/lib/components/substrate/TextIngest.svelte` - Memory creation with auto-naming
- `src/lib/stores/matter.ts` - MemoryMatter interface
- `src/lib/state/pool.svelte.ts` - State pattern to follow
- `src/lib/components/vision/ProcessingProgress.svelte` - Progress UI pattern
