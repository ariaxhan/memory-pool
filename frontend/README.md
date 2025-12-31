# Synthesis Pool Frontend

Web interface for the Synthesis Pool personal data archaeology system. A dark, bioluminescent interface for browsing, filtering, and synthesizing memory matter.

## Overview

The frontend is a SvelteKit application that provides:
- **Memory matter browsing** with advanced filtering and search
- **Synthesis creation** from selected memories
- **Data visualizations** (timeline, heatmap, scatter, networks)
- **Pool state dashboard** with health indicators
- **CSV import/export** functionality

## Design Aesthetic: Bioluminescent Void

The interface embodies a "deep water" aesthetic:
- Deep blues and blacks (crushing depths)
- Bioluminescent accents (cyan, teal, amber, coral)
- Slow breathing animations
- Organic warning colors
- Sonar-inspired loading states

Think: deep-sea creatures making their own light, not cyberpunk neon.

## Quick Start

### Prerequisites

- Node.js 18+ and npm
- API backend running on `http://localhost:8000`

### Installation

```bash
# From project root
cd frontend

# Install dependencies
npm install
```

### Development

```bash
# Start dev server
npm run dev
```

The app will be available at: `http://localhost:5173`

### Building for Production

```bash
# Create production build
npm run build

# Preview production build
npm run preview
```

## Dependencies

### Core Framework
- **SvelteKit** - Full-stack framework for Svelte
- **Svelte 5** - Reactive UI framework
- **Vite** - Build tool and dev server

### Visualization
- **Plotly.js** - Interactive charts and graphs

### Development
- **TypeScript** - Type safety
- **svelte-check** - Type checking for Svelte files

See `package.json` for specific versions.

## Project Structure

```
frontend/
├── src/
│   ├── routes/           # SvelteKit pages
│   │   ├── +page.svelte              # Dashboard (Observe)
│   │   ├── matter/
│   │   │   └── +page.svelte          # Browse memory matter
│   │   ├── synthesize/
│   │   │   └── +page.svelte          # Create synthesis outputs
│   │   ├── visualize/
│   │   │   └── +page.svelte          # Data visualizations
│   │   └── import/
│   │       └── +page.svelte          # CSV import
│   │
│   ├── lib/              # Reusable code
│   │   ├── components/   # Svelte components
│   │   ├── stores/       # State management
│   │   ├── api/          # API client
│   │   └── types/        # TypeScript types
│   │
│   ├── app.html          # HTML template
│   └── app.css           # Global styles
│
├── static/               # Static assets
├── package.json
└── vite.config.ts
```

## Routes

| Path | Description |
|------|-------------|
| `/` | Dashboard - Pool state, health indicators, distress signals |
| `/matter` | Browse and filter memory matter entries |
| `/synthesize` | View and create synthesis outputs |
| `/visualize` | Interactive data visualizations |
| `/import` | Import CSV data |

## Key Features

### 1. Memory Matter Browser (`/matter`)
- Scrollable list of all memory matter
- Multi-column filtering (layers, tags, toxicity, nutrient, dates)
- Full-text search across raw content
- Multi-select for bulk operations
- Detail view with inline editing

### 2. Synthesis Flow (`/synthesize`)
- Multi-step guided synthesis creation
- Type selection (medicine, material, fuel, toxin, unknown)
- Automatic source linking
- Concentration slider
- Browse existing synthesis outputs

### 3. Visualizations (`/visualize`)
- **Timeline Density**: When memories occurred (histogram)
- **Layer Heatmap**: Life areas over time
- **Toxicity vs Nutrient**: Scatter plot of hurt vs insight
- **Tag Network**: Co-occurrence graph
- **Synthesis Flow**: Memory → synthesis relationships
- All charts expandable to fullscreen

### 4. Pool Dashboard (`/`)
- Health orb with animated states (thriving, stressed, traumatized, dissociated)
- Matter count and statistics
- Distress signal detection
- Recent activity feed
- Contamination warnings

### 5. CSV Import (`/import`)
- Drag-and-drop CSV files
- Paste CSV text directly
- Validation and preview before import
- Error highlighting
- Merge with existing data

## State Management

The app uses Svelte stores for state:
- `matterStore` - Memory matter data
- `synthesisStore` - Synthesis outputs
- `poolStore` - Pool state and statistics
- `filterStore` - Active filters and search

Data persists in the backend CSV files via the API.

## API Integration

The frontend connects to the FastAPI backend at `http://localhost:8000/api/`.

Key API calls:
- `GET /api/matter` - Fetch memory matter (with filters)
- `POST /api/matter` - Create new matter
- `PUT /api/matter/{id}` - Update matter
- `DELETE /api/matter/{id}` - Delete matter
- `GET /api/synthesis` - Fetch synthesis outputs
- `POST /api/synthesis` - Create synthesis
- `GET /api/pool/state` - Get pool health
- `GET /api/pool/stats` - Get statistics
- `GET /api/export/matter.csv` - Export data

## Design System

### Colors

**Backgrounds:**
- Deep water: `#0a0e1a` (almost black with blue)
- Surface: `#0f1419` (slightly lighter)

**Text:**
- Primary: `#e8dcc4` (warm bone white)
- Secondary: `#94a3b8` (muted blue-gray)

**Accents:**
- Bioluminescent cyan: `#22d3ee`
- Deep teal: `#14b8a6`
- Amber glow: `#fbbf24`
- Coral warning: `#fb923c`
- Violet depth: `#a78bfa`

**Toxicity/Nutrient:**
- High toxicity: Coral pulse
- High nutrient: Cyan inner glow
- Neutral: Bone text

### Typography

- **Monospace**: For IDs, timestamps, data
- **Sans-serif**: For labels, navigation
- **Light weight**: Default, bold only for emphasis

### Animations

All animations are slow and organic:
- Background breathes gently
- Items glow brighter on hover
- Loading states use sonar ping ripples
- Success shows ripple spread
- Transitions fade through depth

## Development Workflow

### Type Checking

```bash
# Check types
npm run check

# Watch mode
npm run check:watch
```

### Hot Module Replacement

Vite provides instant HMR during development. Changes to Svelte components update immediately without page reload.

### Building

```bash
# Production build
npm run build

# Output: /build directory
```

## Common Tasks

### Adding a New Page

1. Create `src/routes/your-page/+page.svelte`
2. Add navigation link in layout component
3. Define any API calls in `src/lib/api/`
4. Create stores if needed in `src/lib/stores/`

### Creating a Component

```svelte
<!-- src/lib/components/YourComponent.svelte -->
<script lang="ts">
  // Your TypeScript code
  export let prop: string;
</script>

<div class="your-component">
  {prop}
</div>

<style>
  .your-component {
    /* Component-scoped styles */
  }
</style>
```

### Adding a Visualization

1. Import Plotly: `import Plotly from 'plotly.js-dist-min'`
2. Create chart config with dark theme colors
3. Use `Plotly.newPlot(element, data, layout, config)`
4. Match the bioluminescent aesthetic

## Troubleshooting

### "API fetch failed"

**Issue**: Frontend can't reach backend

**Solution**:
- Verify API is running at `http://localhost:8000`
- Check browser console for CORS errors
- Ensure CORS origins are configured in API `main.py`

### "404 Not Found"

**Issue**: SvelteKit route not found

**Solution**:
- Check route file naming: `+page.svelte` for pages
- Verify directory structure in `src/routes/`
- Clear `.svelte-kit` cache: `rm -rf .svelte-kit && npm run dev`

### Build Errors

**Issue**: Type errors or build failures

**Solution**:
```bash
# Clean node_modules and reinstall
rm -rf node_modules package-lock.json
npm install

# Clear SvelteKit cache
rm -rf .svelte-kit

# Rebuild
npm run build
```

### Plotly Not Loading

**Issue**: Visualizations don't render

**Solution**:
- Check that `plotly.js-dist-min` is installed
- Verify DOM element exists before calling `Plotly.newPlot()`
- Check browser console for errors

## Related Documentation

- **API README**: `/api/README.md` - Backend API setup
- **Main README**: `/README.md` - Full system overview
- **POOL-INTERFACE-SEED**: `/seeds/POOL-INTERFACE-SEED.MD` - Design philosophy
- **SYSTEM_MAP.md**: `/.pool/SYSTEM_MAP.md` - Full stack architecture

## Next Steps

After starting the frontend:
1. Ensure API is running: `cd ../api && python -m uvicorn main:app --reload`
2. Open http://localhost:5173
3. Navigate to `/import` to add CSV data
4. Browse matter at `/matter`
5. Create synthesis at `/synthesize`
6. View patterns at `/visualize`
