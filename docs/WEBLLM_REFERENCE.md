# WebLLM Reference Guide

Browser-side LLM inference using @mlc-ai/web-llm.

---

## Summary

WebLLM is a high-performance in-browser LLM inference engine that runs entirely client-side using WebGPU acceleration. No server required. Models are cached locally after first download. OpenAI-compatible API makes integration straightforward. Small models (135M-1.7B) can run on modest hardware with sub-100ms latency.

## Mental Model

Think of WebLLM as "local OpenAI in your browser":
- First visit: download model (~100MB-8GB depending on model)
- Subsequent visits: load from IndexedDB cache (fast)
- All inference: runs on GPU via WebGPU (no network calls)
- API: identical to OpenAI chat completions

The tradeoff: initial download time for complete privacy and offline capability.

---

## 1. Installation

```bash
# npm
npm install @mlc-ai/web-llm

# yarn
yarn add @mlc-ai/web-llm

# pnpm
pnpm install @mlc-ai/web-llm
```

**CDN (for quick prototyping):**
```javascript
import * as webllm from "https://esm.run/@mlc-ai/web-llm";
```

---

## 2. Available Models

### Ultra-Small (< 500M) - Best for Memory Naming

| Model ID | Parameters | Use Case |
|----------|------------|----------|
| `SmolLM2-135M-Instruct-q0f16-MLC` | 135M | Fastest, minimal VRAM |
| `SmolLM2-360M-Instruct-q4f16_1-MLC` | 360M | Good balance |
| `Qwen2.5-0.5B-Instruct-q4f16_1-MLC` | 500M | Better reasoning |
| `Qwen3-0.6B-q4f16_1-MLC` | 600M | Latest architecture |

### Small (1-2B) - Good Quality/Speed Balance

| Model ID | Parameters | Use Case |
|----------|------------|----------|
| `Llama-3.2-1B-Instruct-q4f32_1-MLC` | 1B | General purpose |
| `TinyLlama-1.1B-Chat-v1.0-q4f16_1-MLC` | 1.1B | Fast chat |
| `SmolLM2-1.7B-Instruct-q4f16_1-MLC` | 1.7B | Best small quality |
| `Qwen2.5-1.5B-Instruct-q4f16_1-MLC` | 1.5B | Strong reasoning |
| `Qwen3-1.7B-q4f16_1-MLC` | 1.7B | Hybrid thinking mode |

### Medium (2-4B) - Higher Quality

| Model ID | Parameters | Use Case |
|----------|------------|----------|
| `Gemma-2-2b-it-q4f16_1-MLC` | 2B | Google quality |
| `Llama-3.2-3B-Instruct-q4f16_1-MLC` | 3B | Best 3B |
| `Phi-3.5-mini-instruct-q4f16_1-MLC` | 3.8B | Microsoft, strong reasoning |

### Accessing Full Model List

```typescript
import { prebuiltAppConfig } from "@mlc-ai/web-llm";

// Get all available models
const models = prebuiltAppConfig.model_list;
console.log(models.map(m => m.model_id));
```

---

## 3. Basic Usage Patterns

### Engine Initialization

**Method 1: Factory Function (Recommended)**
```typescript
import { CreateMLCEngine } from "@mlc-ai/web-llm";

const engine = await CreateMLCEngine("SmolLM2-360M-Instruct-q4f16_1-MLC", {
  initProgressCallback: (progress) => {
    console.log(`Loading: ${progress.text}`);
    // progress.progress is 0-1 for download progress
  }
});
```

**Method 2: Separate Instantiation**
```typescript
import { MLCEngine } from "@mlc-ai/web-llm";

const engine = new MLCEngine({
  initProgressCallback: (progress) => console.log(progress.text)
});

// Load model later
await engine.reload("SmolLM2-360M-Instruct-q4f16_1-MLC");
```

### Chat Completions (Non-Streaming)

```typescript
const response = await engine.chat.completions.create({
  messages: [
    { role: "system", content: "You are a helpful assistant." },
    { role: "user", content: "Hello!" }
  ],
  temperature: 0.7,
  max_tokens: 100
});

console.log(response.choices[0].message.content);
console.log(response.usage); // { prompt_tokens, completion_tokens, total_tokens }
```

### Streaming Responses

```typescript
const stream = await engine.chat.completions.create({
  messages: [
    { role: "system", content: "You are a helpful assistant." },
    { role: "user", content: "Write a haiku about code." }
  ],
  stream: true,
  stream_options: { include_usage: true }
});

let fullResponse = "";
for await (const chunk of stream) {
  const delta = chunk.choices[0]?.delta?.content || "";
  fullResponse += delta;
  console.log(delta); // Print token by token
}
```

---

## 4. Memory and Performance Considerations

### VRAM Requirements (Approximate)

| Model Size | Quantization | VRAM Needed |
|------------|--------------|-------------|
| 135M | q0f16 | ~300MB |
| 360M | q4f16 | ~400MB |
| 1B | q4f32 | ~1GB |
| 1.5-2B | q4f16 | ~1.5GB |
| 3B | q4f16 | ~2.5GB |
| 7-8B | q4f32 | ~5-6GB |

### Performance Characteristics

- **Initial load**: 30s-3min depending on model size and network
- **Cached load**: 5-15s (from IndexedDB)
- **Inference speed**: 10-50 tokens/sec on modern GPUs
- **SmolLM-135M**: Can achieve <100ms latency for short prompts

### Browser Memory Usage

Browser environments add overhead:
- ~2GB total memory for small models
- WASM overhead is significant
- Close other tabs for best performance

### Hardware Requirements

- **Minimum**: WebGPU-capable browser (Chrome 113+, Edge 113+, Firefox Nightly)
- **Recommended**: Discrete GPU with 4GB+ VRAM
- **Fallback**: Integrated graphics work for small models (<1B)

---

## 5. Code Examples

### Complete Initialization with Progress UI

```typescript
import { CreateMLCEngine, InitProgressReport } from "@mlc-ai/web-llm";

let loadingState = $state({
  progress: 0,
  text: "Initializing...",
  isLoading: true
});

async function initEngine() {
  const engine = await CreateMLCEngine("SmolLM2-360M-Instruct-q4f16_1-MLC", {
    initProgressCallback: (report: InitProgressReport) => {
      loadingState.progress = report.progress;
      loadingState.text = report.text;
    }
  });

  loadingState.isLoading = false;
  return engine;
}
```

### Chat Completions with Error Handling

```typescript
import { CreateMLCEngine, MLCEngine } from "@mlc-ai/web-llm";

async function generateResponse(
  engine: MLCEngine,
  userMessage: string,
  systemPrompt: string = "You are a helpful assistant."
): Promise<string> {
  try {
    const response = await engine.chat.completions.create({
      messages: [
        { role: "system", content: systemPrompt },
        { role: "user", content: userMessage }
      ],
      temperature: 0.7,
      max_tokens: 150
    });

    return response.choices[0].message.content || "";
  } catch (error) {
    console.error("Generation failed:", error);
    throw error;
  }
}
```

### Streaming with Abort Controller

```typescript
async function streamResponse(
  engine: MLCEngine,
  messages: Array<{ role: string; content: string }>,
  onToken: (token: string) => void,
  signal?: AbortSignal
): Promise<string> {
  const stream = await engine.chat.completions.create({
    messages,
    stream: true,
    temperature: 0.7
  });

  let fullResponse = "";

  for await (const chunk of stream) {
    if (signal?.aborted) {
      await engine.interruptGenerate();
      break;
    }

    const token = chunk.choices[0]?.delta?.content || "";
    fullResponse += token;
    onToken(token);
  }

  return fullResponse;
}
```

### Model Caching Verification

```typescript
import { hasModelInCache, deleteModelFromCache } from "@mlc-ai/web-llm";

const modelId = "SmolLM2-360M-Instruct-q4f16_1-MLC";

// Check if model is cached
const isCached = await hasModelInCache(modelId);
console.log(`Model cached: ${isCached}`);

// Delete from cache if needed
if (isCached) {
  await deleteModelFromCache(modelId);
}
```

### Web Worker Implementation

**worker.ts:**
```typescript
import { WebWorkerMLCEngineHandler } from "@mlc-ai/web-llm";

const handler = new WebWorkerMLCEngineHandler();

self.onmessage = (msg: MessageEvent) => {
  handler.onmessage(msg);
};
```

**main.ts:**
```typescript
import { CreateWebWorkerMLCEngine } from "@mlc-ai/web-llm";

const worker = new Worker(
  new URL("./worker.ts", import.meta.url),
  { type: "module" }
);

const engine = await CreateWebWorkerMLCEngine(
  worker,
  "SmolLM2-360M-Instruct-q4f16_1-MLC",
  {
    initProgressCallback: (progress) => console.log(progress.text)
  }
);
```

---

## 6. SvelteKit Integration

### Client-Only Loading

WebLLM must run client-side. Use dynamic imports or browser checks.

**src/lib/llm/engine.ts:**
```typescript
import type { MLCEngine } from "@mlc-ai/web-llm";

let engineInstance: MLCEngine | null = null;
let enginePromise: Promise<MLCEngine> | null = null;

export async function getEngine(
  modelId: string = "SmolLM2-360M-Instruct-q4f16_1-MLC",
  onProgress?: (progress: { text: string; progress: number }) => void
): Promise<MLCEngine> {
  // Return existing engine
  if (engineInstance) return engineInstance;

  // Return pending initialization
  if (enginePromise) return enginePromise;

  // Initialize new engine
  enginePromise = (async () => {
    const { CreateMLCEngine } = await import("@mlc-ai/web-llm");

    engineInstance = await CreateMLCEngine(modelId, {
      initProgressCallback: onProgress
    });

    return engineInstance;
  })();

  return enginePromise;
}

export async function resetEngine(): Promise<void> {
  if (engineInstance) {
    await engineInstance.unload();
    engineInstance = null;
    enginePromise = null;
  }
}
```

### Svelte 5 Component Example

**src/lib/components/LLMChat.svelte:**
```svelte
<script lang="ts">
  import { onMount } from "svelte";
  import { getEngine } from "$lib/llm/engine";
  import type { MLCEngine } from "@mlc-ai/web-llm";

  let engine: MLCEngine | null = $state(null);
  let loading = $state(true);
  let loadProgress = $state({ text: "Initializing...", progress: 0 });
  let input = $state("");
  let response = $state("");
  let generating = $state(false);

  onMount(async () => {
    try {
      engine = await getEngine("SmolLM2-360M-Instruct-q4f16_1-MLC", (p) => {
        loadProgress = { text: p.text, progress: p.progress };
      });
      loading = false;
    } catch (error) {
      console.error("Failed to load engine:", error);
      loadProgress.text = "Failed to load model";
    }
  });

  async function generate() {
    if (!engine || !input.trim()) return;

    generating = true;
    response = "";

    const stream = await engine.chat.completions.create({
      messages: [{ role: "user", content: input }],
      stream: true
    });

    for await (const chunk of stream) {
      response += chunk.choices[0]?.delta?.content || "";
    }

    generating = false;
  }
</script>

{#if loading}
  <div class="loading">
    <p>{loadProgress.text}</p>
    <progress value={loadProgress.progress} max="1"></progress>
  </div>
{:else}
  <div class="chat">
    <textarea bind:value={input} placeholder="Enter your message..."></textarea>
    <button onclick={generate} disabled={generating}>
      {generating ? "Generating..." : "Send"}
    </button>
    {#if response}
      <div class="response">{response}</div>
    {/if}
  </div>
{/if}

<style>
  .loading {
    padding: var(--space-4);
  }

  progress {
    width: 100%;
    height: var(--space-2);
  }

  .chat {
    display: flex;
    flex-direction: column;
    gap: var(--space-3);
  }

  textarea {
    background: var(--surface-1);
    color: var(--text-primary);
    border: 1px solid var(--border-subtle);
    padding: var(--space-3);
    min-height: 100px;
  }

  button {
    background: var(--glow-cyan);
    color: var(--void-0);
    padding: var(--space-2) var(--space-4);
    border: none;
    cursor: pointer;
  }

  button:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  .response {
    background: var(--surface-0);
    padding: var(--space-3);
    white-space: pre-wrap;
  }
</style>
```

### Web Worker in SvelteKit

**src/lib/workers/llm.worker.ts:**
```typescript
import { WebWorkerMLCEngineHandler } from "@mlc-ai/web-llm";

const handler = new WebWorkerMLCEngineHandler();
self.onmessage = (msg: MessageEvent) => handler.onmessage(msg);
```

**src/lib/llm/worker-engine.ts:**
```typescript
import { browser } from "$app/environment";
import type { MLCEngine } from "@mlc-ai/web-llm";

let workerEngine: MLCEngine | null = null;

export async function getWorkerEngine(
  modelId: string,
  onProgress?: (progress: { text: string; progress: number }) => void
): Promise<MLCEngine> {
  if (!browser) throw new Error("WebLLM requires browser environment");
  if (workerEngine) return workerEngine;

  const { CreateWebWorkerMLCEngine } = await import("@mlc-ai/web-llm");

  const worker = new Worker(
    new URL("../workers/llm.worker.ts", import.meta.url),
    { type: "module" }
  );

  workerEngine = await CreateWebWorkerMLCEngine(worker, modelId, {
    initProgressCallback: onProgress
  });

  return workerEngine;
}
```

### Vite Configuration

**vite.config.ts:**
```typescript
import { sveltekit } from "@sveltejs/kit/vite";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [sveltekit()],
  optimizeDeps: {
    exclude: ["@mlc-ai/web-llm"]
  },
  worker: {
    format: "es"
  }
});
```

---

## 7. Recommended Model for Memory Naming

For the Memory Pool use case (generating short, creative names for memories), prioritize:

1. **Speed**: Sub-second response time
2. **Size**: Minimal download/VRAM
3. **Quality**: Good enough for 3-10 word outputs

### Recommendation: SmolLM2-360M-Instruct-q4f16_1-MLC

**Why:**
- 360M parameters: ~400MB download, ~400MB VRAM
- Fast: 30-50 tokens/sec on integrated graphics
- Instruction-tuned: follows naming prompts well
- Good balance of quality and speed

**Alternative for ultra-low resources:**
- `SmolLM2-135M-Instruct-q0f16-MLC` (~250MB, fastest)

**Alternative for better quality:**
- `Qwen2.5-0.5B-Instruct-q4f16_1-MLC` (500M, stronger reasoning)

### Example: Memory Naming Prompt

```typescript
const systemPrompt = `You are a memory naming assistant. Given a memory description, create a short, evocative name (3-7 words). Be creative and poetic. Output ONLY the name, nothing else.`;

async function generateMemoryName(engine: MLCEngine, rawMemory: string): Promise<string> {
  const response = await engine.chat.completions.create({
    messages: [
      { role: "system", content: systemPrompt },
      { role: "user", content: rawMemory }
    ],
    temperature: 0.8,
    max_tokens: 20
  });

  return response.choices[0].message.content?.trim() || "Unnamed Memory";
}
```

---

## Best Practices Summary

1. **Always use Web Workers** for production to prevent UI blocking
2. **Show loading progress** - model downloads can take 30s-3min
3. **Handle errors gracefully** - WebGPU may not be available
4. **Check for cached models** before showing full loading UI
5. **Use small models** for simple tasks (naming, classification)
6. **Set reasonable max_tokens** to control response length
7. **Use streaming** for better perceived performance
8. **Singleton pattern** for engine to avoid multiple model loads

---

## Sources

- [WebLLM GitHub Repository](https://github.com/mlc-ai/web-llm)
- [WebLLM Documentation](https://webllm.mlc.ai/docs/)
- [WebLLM Basic Usage](https://webllm.mlc.ai/docs/user/basic_usage.html)
- [Mozilla AI: 3W for In-Browser AI](https://blog.mozilla.ai/3w-for-in-browser-ai-webllm-wasm-webworkers/)
- [SLMs in Browser Guide](https://ashishware.com/2025/11/16/slm_in_browser/)
- [SmolLM HuggingFace Blog](https://huggingface.co/blog/smollm)
- [Qwen3 Technical Report](https://arxiv.org/pdf/2505.09388)
- [Chrome Model Caching Guide](https://developer.chrome.com/docs/ai/cache-models)
- [SvelteKit Web Worker Example](https://github.com/mvasigh/sveltekit-web-worker-example)
