# Plan: Claude Agent SDK Integration

## Goal

Add Claude Agent SDK as a secondary LLM engine alongside Ollama, enabling agentic capabilities (file operations, bash commands, web search, subagents) for complex memory archaeology tasks while preserving Ollama for fast, local, free inference.

## Done-When

- [ ] Claude Agent SDK installed in frontend
- [ ] SvelteKit server route (`/api/agent/+server.ts`) handles SDK queries with streaming
- [ ] Agent store (`agent.ts`) manages state with streaming updates
- [ ] UI component allows agent interactions with preset selection
- [ ] Tool presets defined (read_only, data_ops, full)
- [ ] Hybrid routing: simple queries -> Ollama, complex agentic tasks -> Claude SDK
- [ ] ANTHROPIC_API_KEY handled via environment variable

## Assumptions (Confirmed)

1. **Architecture**: Frontend calls SvelteKit server route, which calls Claude Agent SDK
   - Rationale: SDK is TypeScript, runs server-side, needs file system access

2. **Streaming**: Use Server-Sent Events (SSE) from SvelteKit to frontend
   - Rationale: SDK returns async iterator, SSE is natural fit for streaming

3. **Tool Permissions**: Three presets for initial implementation
   - `read_only`: Read, Glob, Grep (safe analysis)
   - `data_ops`: + Write, Edit (CSV modifications)
   - `full`: + Bash, WebSearch (system automation)

4. **Filesystem Access**: FULL FILESYSTEM ACCESS (user confirmed)
   - Working directory defaults to memory-pool project
   - Agent can access any path on the system

5. **Model**: Use `claude-sonnet-4-5` (balanced cost/capability)
   - Can make configurable later

6. **UI Integration**: BOTH (user confirmed)
   - Separate /agent route for dedicated agent interface
   - Mode toggle in existing chat to switch between Ollama and Claude Agent

7. **Budget**: NO LIMIT (user confirmed)
   - No spending cap per query

## Investigation Findings

### Current Architecture

```
Frontend (SvelteKit 5)
    |
    | Vite proxy /api -> localhost:8000
    v
FastAPI Backend (Python)
    |
    v
Ollama (llama3.2)
```

### Key Patterns Observed

1. **API Client** (`frontend/src/lib/api/client.ts`):
   - Centralized fetch wrapper
   - All calls go through `/api` prefix
   - No streaming support currently (uses standard fetch)

2. **Ollama Client** (`llm/client.py`):
   - Python-based, synchronous requests
   - Single-turn and multi-turn chat
   - No streaming to frontend

3. **Stores Pattern** (`frontend/src/lib/stores/`):
   - Svelte writable stores for state
   - Async functions update stores
   - Loading/error state handling

4. **No SvelteKit Server Routes**:
   - All API calls proxy to FastAPI
   - No `+server.ts` files exist
   - This is the integration point for Claude SDK

### Claude Agent SDK API (from docs)

```typescript
import { query } from "@anthropic-ai/claude-agent-sdk";

const response = query({
  prompt: "Task description",
  options: {
    model: "claude-sonnet-4-5",
    workingDirectory: "/path/to/project",
    systemPrompt: "Custom instructions",
    permissionMode: "default", // or "acceptEdits", "bypassPermissions"
    tools: ["Read", "Glob", "Grep"], // or preset
    disallowedTools: ["Bash"], // exclude specific tools
    canUseTool: async (toolName, input) => {
      // Custom permission logic
      return { behavior: "allow" }; // or "deny", "ask"
    },
    maxBudgetUsd: 5.0 // optional spending limit
  }
});

// Streaming async iterator
for await (const message of response) {
  switch (message.type) {
    case 'assistant': // Text content
    case 'tool_call': // Tool being executed
    case 'tool_result': // Tool output
    case 'error': // Error occurred
    case 'system': // Session info
  }
}
```

## Implementation Steps

### Phase 1: Infrastructure

1. [ ] Install Claude Agent SDK in frontend
   ```bash
   cd frontend && npm install @anthropic-ai/claude-agent-sdk
   ```

2. [ ] Create environment variable handling
   - Add `ANTHROPIC_API_KEY` to `.env` (gitignored)
   - SvelteKit loads from `$env/static/private`

3. [ ] Create SvelteKit server route: `frontend/src/routes/api/agent/+server.ts`
   - POST handler for agent queries
   - SSE streaming response
   - Tool preset configuration

### Phase 2: Core Integration

4. [ ] Create agent types: `frontend/src/lib/types/agent.ts`
   - AgentMessage, AgentConfig, ToolPreset types
   - Request/response interfaces

5. [ ] Create agent store: `frontend/src/lib/stores/agent.ts`
   - State management for agent conversations
   - Streaming message accumulation
   - Preset selection

6. [ ] Create agent API client methods in `frontend/src/lib/api/client.ts`
   - `agentQuery()` with SSE handling
   - EventSource for streaming

### Phase 3: UI

7. [ ] Create agent panel component: `frontend/src/lib/components/agent/AgentPanel.svelte`
   - Preset selector (read_only, data_ops, full)
   - Message display with tool badges
   - Input form

8. [ ] Create agent route: `frontend/src/routes/agent/+page.svelte`
   - Full-page agent interface
   - Memory context integration

### Phase 4: Advanced Features

9. [ ] Add memory context injection
   - Pass relevant memory IDs to agent
   - Agent can read CSV files directly

10. [ ] Add custom permission callback
    - Prevent destructive operations
    - Log tool usage

### Phase 5: Validation

11. [ ] Test with simple read-only query
12. [ ] Test with data modification (CSV edit)
13. [ ] Test streaming display
14. [ ] Verify error handling

## File Structure

```
frontend/
  src/
    routes/
      api/
        agent/
          +server.ts       # NEW: SSE endpoint for agent
      agent/
        +page.svelte       # NEW: Agent UI page
    lib/
      types/
        agent.ts           # NEW: TypeScript types
      stores/
        agent.ts           # NEW: Agent state store
      components/
        agent/
          AgentPanel.svelte    # NEW: Main agent component
          MessageList.svelte   # NEW: Message display
          PresetSelector.svelte # NEW: Tool preset picker
      api/
        client.ts          # MODIFY: Add agent methods
```

## Rollback Plan

1. All changes are additive (new files)
2. Existing Ollama integration unchanged
3. Can remove agent feature by deleting:
   - `frontend/src/routes/api/agent/`
   - `frontend/src/routes/agent/`
   - `frontend/src/lib/stores/agent.ts`
   - `frontend/src/lib/types/agent.ts`
   - `frontend/src/lib/components/agent/`
4. Revert `client.ts` changes

## Key Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Integration point | SvelteKit server routes | TypeScript SDK, needs server-side execution |
| Streaming method | Server-Sent Events | Natural fit for async iterator |
| Permission model | Three presets + custom callback | Balance simplicity and control |
| UI placement | Separate /agent route | Don't disrupt existing chat |
| Backend | Keep FastAPI for Ollama | Don't break what works |

## User Preferences (Confirmed)

- Filesystem: Full access
- UI: Both separate route AND chat integration
- Budget: No limit

---
Created: 2026-01-11
Completed: 2026-01-11
Status: COMPLETED
