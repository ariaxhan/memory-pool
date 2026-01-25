# Memory Pool — Unified Vision Document
**Zero-Knowledge Personal Memory Archaeology**

---

## Core Thesis

**Your memories are matter. Physics protects them. LLMs synthesize them. The browser does everything.**

Traditional memory apps fail because:
1. They require trust (server sees your data)
2. They're simplistic (tags and search)
3. They're isolated (no cross-pollination with other tools)

Memory Pool succeeds by:
1. **Zero-knowledge**: Event-horizon encryption, client-side everything
2. **Intelligent**: LLM-powered synthesis, pattern detection, emergence
3. **Unified**: One system that absorbs patterns from all your projects

---

## What We're Building

A web application where:
- **Password = Vault**: Deterministic key derivation unlocks your encrypted memory vault
- **Local Processing**: All LLM synthesis, embeddings, search happen in browser (WebLLM + local models)
- **Cloudflare = Dumb Storage**: Pages (UI) + Workers (sync API) + R2 (encrypted blobs) + D1 (metadata)
- **Physics-Gated Encryption**: Event-horizon scrambling protects data at rest
- **Autonomous Synthesis**: Browser-side bacteria discover patterns, synthesize insights

---

## Architecture: The Convergence

### From Your Projects

| Project | What We Take | How We Use It |
|---------|--------------|---------------|
| **event-horizon** | Physics-informed encryption (SYK scrambling, chimera states) | Client-side vault encryption, password → vault ID derivation |
| **nowadays (hotel-parser)** | LLM structured extraction patterns, confidence scoring | Memory ingestion from various sources, structured data extraction |
| **overlap (video filter)** | Real-time client-side processing, MediaPipe patterns | Browser-side synthesis pipeline, performance optimization |
| **memory-pool (current)** | Bacteria synthesis, pool metaphor, CSV data model | Core domain logic, synthesis algorithms |
| **go-voice** | Real-time processing patterns | Future: voice memo ingestion and transcription |

### Technology Unification

```
┌─────────────────────────────────────────────────────────────────┐
│  BROWSER (All intelligence happens here)                        │
│                                                                  │
│  ┌────────────────┐  ┌────────────────┐  ┌─────────────────┐   │
│  │ Event Horizon  │  │  WebLLM        │  │  Synthesis      │   │
│  │ Encryption     │  │  (Llama/Phi)   │  │  Bacteria       │   │
│  │                │  │                │  │                 │   │
│  │ • SYK scramble │  │ • Auto-naming  │  │ • Pattern       │   │
│  │ • Derive vault │  │ • Synthesis    │  │   detection     │   │
│  │   ID from pwd  │  │ • Oracle       │  │ • Cluster       │   │
│  │ • Encrypt/     │  │   analysis     │  │   discovery     │   │
│  │   decrypt      │  │                │  │ • Emergence     │   │
│  └────────┬───────┘  └────────┬───────┘  └────────┬────────┘   │
│           │                   │                   │            │
│           └───────────────────┼───────────────────┘            │
│                               ▼                                │
│                    ┌──────────────────┐                        │
│                    │  SvelteKit UI    │                        │
│                    │  (Svelte 5 runes)│                        │
│                    │  • Dark theme    │                        │
│                    │  • Depth view    │                        │
│                    │  • Timeline      │                        │
│                    └──────────┬───────┘                        │
└───────────────────────────────┼────────────────────────────────┘
                                │ (encrypted blobs only)
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│  CLOUDFLARE (Blind infrastructure)                              │
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │ Pages        │  │ Workers API  │  │ R2 / D1              │  │
│  │ (Static UI)  │  │ (Sync only)  │  │ (Encrypted storage)  │  │
│  │              │  │              │  │                      │  │
│  │ • Host app   │  │ • GET/PUT    │  │ R2: Vault blobs      │  │
│  │ • HTTPS      │  │   vault blob │  │ D1: Metadata only    │  │
│  │ • CDN        │  │ • No decrypt │  │  • vault_id          │  │
│  │              │  │ • No process │  │  • size              │  │
│  │              │  │              │  │  • updated_at        │  │
│  └──────────────┘  └──────────────┘  └──────────────────────┘  │
│                                                                  │
│  ⚠️  Server NEVER sees plaintext. Only encrypted blobs.          │
└─────────────────────────────────────────────────────────────────┘
```

---

## Data Flow

### Password → Vault Access (Deterministic)
```typescript
// 1. Password derives both vault ID and encryption key
const vaultId = await sha256(password) // Deterministic vault identifier
const encryptionKey = await eventHorizon.deriveKey(password) // Physics-based key

// 2. Fetch encrypted vault from R2
const encryptedBlob = await fetch(`/api/vault/${vaultId}`)

// 3. Decrypt locally
const vault = await eventHorizon.decrypt(encryptedBlob, encryptionKey)

// 4. Load into memory (all in browser)
const memories = parseVaultData(vault)
```

### Write Memory
```typescript
// 1. Create memory locally
const memory = {
  id: generateId(),
  raw: "Had lunch with Sarah. Discussed startup ideas.",
  timestamp_actual: "2026-01-25",
  // ... other fields
}

// 2. Auto-name with WebLLM
memory.name = await webllm.generateName(memory.raw)

// 3. Add to local vault
vault.memories.push(memory)

// 4. Encrypt entire vault
const encryptedBlob = await eventHorizon.encrypt(vault, encryptionKey)

// 5. Upload to R2
await fetch(`/api/vault/${vaultId}`, {
  method: 'PUT',
  body: encryptedBlob
})
```

### Background Synthesis (Browser Worker)
```typescript
// Runs in Web Worker, doesn't block UI
setInterval(async () => {
  // 1. Discover synthesis opportunities
  const clusters = await bacteria.discoverClusters(vault.memories)

  // 2. Auto-synthesize with WebLLM
  for (const cluster of clusters.slice(0, 3)) {
    const synthesis = await webllm.synthesize(cluster.memories)
    vault.syntheses.push(synthesis)
  }

  // 3. Encrypt and sync
  await syncVault()
}, 5 * 60 * 1000) // Every 5 minutes
```

---

## Core Features

### Phase 1: Foundation (MVP)
- [x] SvelteKit UI with dark theme
- [ ] Event-horizon encryption (TS port)
- [ ] Password → vault ID derivation
- [ ] Cloudflare Workers sync API
- [ ] R2 storage for encrypted vaults
- [ ] D1 metadata (vault_id, size, updated_at)
- [ ] Basic CRUD (create, read, update, delete memories)
- [ ] Local-only mode (no sync)

### Phase 2: Intelligence
- [ ] WebLLM integration (Llama 3 or Phi-3)
- [ ] Auto-naming memories
- [ ] Bacteria synthesis (browser-side)
- [ ] Oracle pattern analysis
- [ ] Semantic search (client-side embeddings)
- [ ] Timeline visualization

### Phase 3: Advanced
- [ ] Voice memo ingestion (go-voice patterns)
- [ ] Structured extraction (hotel-parser patterns)
  - Import from emails, PDFs, images
  - Extract structured data with confidence scoring
- [ ] Real-time synthesis preview (overlap patterns)
- [ ] Export options (encrypted backup, plaintext archive)
- [ ] Multi-device sync (same password = same vault)

### Phase 4: Emergence
- [ ] Collision detection across memories
- [ ] Pattern visualization (3D depth view)
- [ ] Hypothesis generation
- [ ] Dream incubation
- [ ] Synthesis lineage tracking

---

## Technical Design Decisions

### Why TypeScript/JS (not Python)?
**Reality**: Cloudflare Workers run V8 (JavaScript), not Python. Browser runs JavaScript.

**Migration Strategy**:
- Port event-horizon crypto core to TypeScript
- Port bacteria synthesis logic to TypeScript
- Keep Python CLI as optional local tool
- Use WebLLM instead of Ollama

### Why WebLLM?
**Pros**:
- Runs entirely in browser (zero backend cost)
- Privacy: No API calls, no server logs
- Fast: GPU acceleration via WebGPU
- Models: Llama 3, Phi-3, Mistral

**Cons**:
- Initial model download (1-3 GB)
- Requires modern browser with WebGPU
- Slower than cloud APIs (but private!)

**Fallback**: Option to use Claude API from client (user provides API key)

### Why Cloudflare?
**Pages**: Free, fast CDN, automatic HTTPS
**Workers**: $5/mo, 100k requests/day free tier
**R2**: $0.015/GB/mo (cheaper than S3)
**D1**: SQLite, 100k reads/day free

**Alternative**: Railway/Fly.io costs $5-20/mo for Python backend

### Data Storage Format
```typescript
interface Vault {
  version: string          // Schema version
  created_at: string       // Vault creation timestamp
  memories: Memory[]       // All memory matter
  syntheses: Synthesis[]   // All synthesis outputs
  config: VaultConfig      // User preferences
}

// Encrypted with event-horizon
// Stored as single blob in R2 at: /vaults/{vaultId}/vault.eh
```

### Event-Horizon Encryption Flow
```
Password
  ↓ (PBKDF2 + salt)
Derived Key Material (256 bits)
  ↓ (split)
  ├─→ Vault ID (SHA-256 hash) → deterministic storage key
  └─→ Encryption Key → SYK scrambling parameters
        ↓
    Vault JSON
        ↓ (SYK scramble)
    Chaotic state (OTOC → 0)
        ↓ (Chimera camouflage)
    Hidden in oscillator states
        ↓ (Resonance lock)
    Encrypted Blob (stored in R2)
```

### LLM Structured Extraction (Hotel Parser Pattern)
```typescript
// From your hotel-parser technical

interface ExtractionResult<T> {
  data: T                        // Extracted structured data
  confidence: number             // 0.0 - 1.0
  source_text: string            // Original text extracted from
  calculation_formula?: string   // If calculated
  notes: string[]               // Extraction notes/warnings
}

// Apply to memory ingestion:
// "Had lunch with Sarah at Tartine. Discussed her startup idea."
//   ↓ (LLM extraction)
// {
//   data: {
//     people: ["Sarah"],
//     locations: ["Tartine"],
//     topics: ["startup idea"],
//     sentiment: "positive"
//   },
//   confidence: 0.85,
//   source_text: "Had lunch with Sarah...",
//   notes: ["Location assumed to be restaurant"]
// }
```

---

## UI/UX Design

### Dark Theme (Bioluminescent Void)
```css
/* Design tokens from current memory-pool */
--void-0: #0a0a0f    /* Background */
--void-1: #12121a    /* Surface */
--glow-amber: #fbbf24
--glow-cyan: #22d3ee
--text-primary: rgba(255, 255, 255, 0.95)
```

### Core Views

**1. Timeline View** (Default)
- Chronological stream of memories
- Visual density indicators
- Synthesis nodes connecting clusters

**2. Depth View** (3D exploration)
- Memories as particles in 3D space
- Distance = semantic similarity
- Brightness = nutrient density
- Color = toxicity level

**3. Synthesis View**
- Grid of synthesis outputs
- Click to see derived memories
- Confidence indicators
- Lineage tracking

**4. Oracle View**
- Pattern analysis dashboard
- Recurring themes
- Temporal patterns
- Relationship graphs

### Interactions

**Memory Creation**:
- Quick add (minimal fields)
- Rich editor (all metadata)
- Batch import (CSV, JSON)
- Voice memo (future)

**Search**:
- Text search (keyword)
- Semantic search (meaning)
- Hybrid search (weighted)
- Filter by layer, toxicity, date, etc.

**Synthesis**:
- Auto-synthesis (bacteria)
- Manual synthesis (select + synthesize)
- Preview before save
- Edit generated output

---

## Security Model

### Threat Model

**What we protect against**:
- ✓ Server compromise (Cloudflare breach)
- ✓ Network eavesdropping (HTTPS + encryption)
- ✓ Weak passwords (PBKDF2 with high iterations)
- ✓ Vault collision (SHA-256 has 2^256 space)

**What we don't protect against**:
- ✗ Client-side attacks (malicious browser extensions)
- ✗ Keyloggers (physical access)
- ✗ Brute force (if password is weak)
- ✗ Quantum computers (event-horizon uses classical crypto)

### Password Requirements
- Minimum 12 characters
- Mix of upper, lower, numbers, symbols
- No common passwords (zxcvbn check)
- Optional: Generate strong password on first use

### Vault ID Collision Risk
```
SHA-256 hash space: 2^256
Earth's population: ~8 billion = 2^33
Collision probability: negligible (< 2^-128)
```

### Encryption Strength
Event-horizon provides:
- Key derivation: PBKDF2-SHA256 (100k iterations)
- Scrambling: SYK model (quantum chaos)
- Camouflage: Kuramoto oscillators
- Lock: Phase transition resonance

**Note**: This is NOT a replacement for AES-256-GCM. Event-horizon is experimental. For production, we'll add standard crypto layer.

---

## Migration Path

### Phase 1: Port Core Logic (Week 1)
**Parallel Agents**:
1. **AGENT-CRYPTO**: Port event-horizon to TypeScript
   - Input: `event-horizon/src/` Python files
   - Output: `memory-pool/lib/crypto/` TS files
   - Focus: `quantum_core.py`, `chimera_mask.py`, `resonance_gate.py`

2. **AGENT-DATA**: Create TypeScript data models
   - Input: Current Python models, CSV schemas
   - Output: `memory-pool/lib/types/` TS interfaces
   - Focus: Vault, Memory, Synthesis, PoolState types

3. **AGENT-BACTERIA**: Port synthesis logic
   - Input: `bacteria.py`, `synthesize_with_llm.py`
   - Output: `memory-pool/lib/bacteria/` TS modules
   - Focus: Cluster discovery, synthesis algorithms

4. **AGENT-API**: Build Cloudflare Workers API
   - Input: Requirements doc
   - Output: `memory-pool/workers/` Hono routes
   - Focus: GET/PUT vault, metadata operations

5. **AGENT-UI**: Refactor SvelteKit for zero-knowledge
   - Input: Current `frontend/` codebase
   - Output: Updated components + stores
   - Focus: Encryption integration, local-first state

6. **AGENT-LLM**: Integrate WebLLM
   - Input: WebLLM docs, current LLM usage
   - Output: `memory-pool/lib/llm/` wrapper
   - Focus: Model loading, inference, prompt engineering

### Phase 2: Test & Deploy (Week 2)
- Integration testing
- Encryption verification
- Performance optimization
- Cloudflare deployment
- Documentation

### Phase 3: Polish (Week 3)
- UI/UX refinement
- Error handling
- Loading states
- Onboarding flow
- Export/import features

---

## Success Metrics

### Technical
- [ ] 100% client-side processing (no plaintext on server)
- [ ] < 2s vault unlock time
- [ ] < 500ms memory save time
- [ ] < 100ms search latency (local)
- [ ] WebLLM synthesis: < 30s per cluster

### User Experience
- [ ] One password = full access
- [ ] Works offline (local-only mode)
- [ ] Syncs across devices (same password)
- [ ] No signup, no email, no tracking
- [ ] Export vault anytime (plaintext JSON)

### Cost
- [ ] $0/month for light usage (Cloudflare free tier)
- [ ] $5/month for 10k daily syncs
- [ ] No per-user cost (zero-knowledge = no user accounts)

---

## Future Vision

### Voice Integration (go-voice patterns)
- Record voice memos in browser
- Transcribe locally (Whisper.cpp WASM)
- Extract structured data
- Link to existing memories

### Multi-Modal Ingestion
- Screenshots (OCR + vision models)
- PDFs (structured extraction)
- Emails (hotel-parser patterns)
- Calendar events (automatic timeline)

### Collaborative Synthesis
- Share encrypted synthesis outputs
- Collaborative pattern detection
- Group memory pools (shared vault)

### Advanced AI
- Hypothesis generation ("What if...")
- Counterfactual reasoning ("What would have happened if...")
- Memory prediction ("You might experience...")
- Dream synthesis (creative combinations)

---

## Why This Will Be Spectacular

### 1. True Privacy
Not "we promise not to look" privacy. Mathematical, physics-backed privacy.

### 2. Unified Intelligence
One system that learns from all your work:
- Encryption from event-horizon
- Extraction from hotel-parser
- Processing from overlap
- Synthesis from memory-pool

### 3. Zero Trust Required
Password is king. Server is dumb storage. You control everything.

### 4. Infinite Scalability
More users = zero additional cost. Each vault is independent.

### 5. Open Source
Anyone can verify, audit, fork, self-host.

---

## Next Steps

1. **Review this vision** - Does it align with your goals?
2. **Validate architecture** - Any concerns about feasibility?
3. **Create parallel execution plan** - 6 agents working simultaneously
4. **Spawn agents** - Start the rewrite
5. **Deploy and test** - Cloudflare Pages + Workers

**Ready to build this?**
