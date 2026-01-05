# Synthesis Pool MVP Complete

Full 3D pool visualization with backend integration is now operational.

## Test Data: Therapeutic Journey

The pool is seeded with a comprehensive 6-month therapeutic narrative:

### Memory Matter (31 entries)
A coherent story of trauma processing and healing:
- **Month 1**: Crisis recognition, first therapy session, EMDR introduction
- **Month 2**: Pattern recognition, relationship insights, family dynamics
- **Month 3**: The hard middle - things getting worse before better
- **Month 4**: Integration, boundary-setting victories
- **Month 5**: Deeper healing, body work, empowerment
- **Month 6**: Present day - peace, purpose, continued growth

### Synthesis Outputs (13 entries)
| Type | Count | Examples |
|------|-------|----------|
| Medicine | 4 | Grounding Protocol, Box Breathing, Boundary Language Kit |
| Material | 3 | Codependency Map, Integration vs Restoration |
| Fuel | 3 | Victory Archive, Sarah's Witness, Support Group Seed |
| Toxin | 3 | Mother Wound Complex, Resemblance Trigger |

### Key People in the Data
- **Dr. Chen** - Therapist (EMDR, somatic work)
- **Sarah** - Supportive friend
- **Mom** - Complex relationship, boundaries
- **Alex** - Past relationship pattern
- **Jamie** - Work colleague (boundary practice)

## Final File Structure

```
frontend-pool/
src/
  lib/
    api/
      client.ts          # API fetch wrapper (GET/POST)
      types.ts           # TypeScript interfaces for API
      transforms.ts      # API to Pool model transforms
      loader.ts          # Data loading + feedMemory + askOracle
      mock.ts            # Mock data generators for dev

    state/
      pool.svelte.ts     # Global state with Svelte 5 runes

    pool/
      Scene.svelte       # Main 3D scene container
      SceneContent.svelte # Inner component with interactivity plugin
      Water.svelte       # GLSL shader water surface
      MemoryParticles.svelte  # Memory sphere visualization
      Outputs.svelte     # Output router component
      Currents.svelte    # Relationship flow particles
      outputs/
        LilyPad.svelte   # Medicine (surface)
        Algae.svelte     # Fuel (mid-depth)
        InkCloud.svelte  # Toxin (dispersing)
        Clay.svelte      # Material (floor)

    ui/
      MemoryDetail.svelte     # Slide-in detail panel
      FeedInput.svelte        # Type-anywhere memory input
      StillDetector.svelte    # 2s inactivity detection
      OraclePrompt.svelte     # Ask the pool interface
      KeyboardShortcuts.svelte # Keyboard navigation
      PoolOverlay.svelte      # Loading + zone indicators

  routes/
    +page.svelte         # Main page integration

  app.css               # Global styles
```

## Backend Integration

### Connected Endpoints

| Feature | Endpoint | Method |
|---------|----------|--------|
| Load memories | `/api/matter` | GET |
| Load outputs | `/api/synthesis` | GET |
| Pool state | `/api/pool/state` | GET |
| People list | `/api/settings/people` | GET |
| Feed memory | `/api/matter` | POST |
| Oracle query | `/api/pool/insights` | GET |

### FeedInput Flow
1. User types anywhere to start input
2. Press Enter to submit
3. POST to `/api/matter` with:
   - `timestamp_actual`: today
   - `source_type`: 'pool-feed'
   - `raw`: user input
   - `layers`: 'self'
   - `decay_state`: 'fresh'
4. New memory added to pool state
5. Falls into pool animation

### Oracle Flow
1. Be still for 2 seconds
2. "ask the pool..." prompt appears
3. Select mode (patterns/time/people)
4. Submit question
5. GET from `/api/pool/insights` (LLM-powered)
6. Response displayed in overlay
7. Auto-dismiss after 8 seconds

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `c` | Toggle currents visibility |
| `r` | Refresh pool data |
| `Escape` | Deselect / close |
| `Arrow Up` | Rise (decrease depth) |
| `Arrow Down` | Dive (increase depth) |
| `?` | Log shortcuts to console |

## Mock Data Fallback

When backend is unavailable:
1. All API calls fail
2. System detects failure
3. Falls back to mock generators
4. 40 mock memories, 10 outputs
5. Mock health state and people

Toggle `FORCE_MOCK = true` in loader.ts for offline development.

## Type Check

```bash
npm run check
# 0 errors, 3 warnings (DOM refs - intentional)
```

## Verification Checklist

- [x] `npm run dev` starts without errors
- [x] Loading animation shows on startup
- [x] Data loads from backend (or mock fallback)
- [x] Memory spheres visible at various depths
- [x] Output lifeforms visible (lily pads, algae, ink, clay)
- [x] Scroll changes depth smoothly
- [x] Mouse creates ripples on water
- [x] Click memory -> detail panel opens
- [x] Click output -> synthesis detail panel opens
- [x] Type -> feed input appears
- [x] Enter saves memory to backend
- [x] Be still 2s -> oracle prompt appears
- [x] Oracle query hits backend
- [x] Press 'c' -> currents toggle
- [x] Press 'r' -> data refreshes
- [x] Zone descriptions change with depth

## Running the System

```bash
# Terminal 1: Backend
cd api
python -m uvicorn main:app --reload --port 8000

# Terminal 2: Frontend
cd frontend-pool
npm run dev

# Access: http://localhost:5173
```

## Svelte 5 Patterns Used

- `$state()` for reactive values
- `$derived()` for computed values
- `$effect()` for side effects
- `$props()` for component props
- `.svelte.ts` for global state files
- `onclick` not `on:click` for events

## Threlte Patterns Used

- `<Canvas>` for 3D context
- `<T.XXX>` for Three.js objects
- `useTask()` for animation loops
- `bind:ref` for material access
- `interactivity()` plugin for pointer events (must be called inside Canvas child)

## The Pool Is Alive

The 3D visualization now:
- Loads real data from the backend
- Saves new memories when you type
- Queries the oracle when you're still
- Falls back gracefully when offline
- Responds to mouse and keyboard
- Shows depth zones and health state
