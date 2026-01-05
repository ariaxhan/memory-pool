# surface — Frontend Operations

Frontend-specific operations: build, test, design system updates, component work.

## What This Does

Handles all frontend-specific tasks that don't fit into other commands.

## Usage

Use when working on:
- UI components
- Design system
- Frontend builds
- Component testing
- Style updates

## Common Operations

### 1. Development Server

```bash
cd frontend
npm run dev

# Opens at http://localhost:5173
# Hot reload enabled
# Vite proxy to backend configured
```

### 2. Production Build

```bash
cd frontend
npm run build

# Output: frontend/build/
# Static files ready for deployment
# Includes all optimizations
```

**Preview build:**
```bash
npm run preview
```

### 3. Component Development

**Create new component:**
```bash
cd frontend/src/lib/components

# Choose appropriate subdirectory:
# - pool/     (dashboard, health, stats)
# - matter/   (list, card, detail, filters)
# - synthesis/ (harvest, outputs)
# - viz/      (charts, graphs)
# - import/   (CSV handling)
# - ui/       (navigation, shared)

# Create component
touch pool/NewComponent.svelte
```

**Component template:**
```svelte
<script lang="ts">
  // Props
  export let data: SomeType;
  
  // State
  let localState = $state(initialValue);
  
  // Derived
  let computed = $derived(localState * 2);
  
  // Effects
  $effect(() => {
    // Side effects here
  });
</script>

<div class="new-component">
  <h3>{data.title}</h3>
  <!-- Component content -->
</div>

<style>
  .new-component {
    /* Use CSS custom properties from app.css */
    background: var(--void-depth-2);
    color: var(--text-primary);
    padding: var(--space-md);
    border-radius: var(--radius-md);
  }
</style>
```

### 4. Design System Updates

**Location:** `frontend/src/app.css`

**CSS Custom Properties:**
```css
/* Void Depths (backgrounds) */
--void-depth-0: #000000;
--void-depth-1: #0a0e14;
--void-depth-2: #121820;
--void-depth-3: #1a2332;

/* Bioluminescence (accents) */
--bio-cyan: #00d9ff;
--bio-teal: #00ffc8;
--bio-amber: #ffb700;
--bio-coral: #ff6b9d;

/* Text */
--text-primary: #e0e6ed;
--text-secondary: #8b95a5;
--text-tertiary: #5a6575;

/* Spacing */
--space-xs: 0.25rem;
--space-sm: 0.5rem;
--space-md: 1rem;
--space-lg: 1.5rem;
--space-xl: 2rem;

/* Motion */
--duration-fast: 150ms;
--duration-normal: 300ms;
--duration-slow: 600ms;
--ease-standard: cubic-bezier(0.4, 0.0, 0.2, 1);
```

**Adding new variable:**
```css
/* In app.css */
:root {
  --new-variable: value;
}

/* Use in component */
.element {
  property: var(--new-variable);
}
```

### 5. Store Management

**Stores location:** `frontend/src/lib/stores/`

**Store pattern:**
```typescript
// matter.ts, synthesis.ts, pool.ts
import { writable, derived } from 'svelte/store';

export const data = writable<Type[]>([]);
export const loading = writable(false);
export const error = writable<string | null>(null);

export const actions = {
  async fetch() {
    loading.set(true);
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

### 6. Type Definitions

**Location:** `frontend/src/lib/stores/*.ts`

**Adding new type:**
```typescript
export interface NewType {
  id: string;
  name: string;
  // ... other fields
}
```

**Using in component:**
```svelte
<script lang="ts">
  import type { NewType } from '$lib/stores/types';
  
  export let item: NewType;
</script>
```

### 7. Routing

**Add new page:**
```bash
cd frontend/src/routes
mkdir new-page
touch new-page/+page.svelte
```

**Page template:**
```svelte
<script lang="ts">
  import { onMount } from 'svelte';
  
  onMount(async () => {
    // Load data
  });
</script>

<div class="page-container">
  <header class="page-header">
    <h1>Page Title</h1>
  </header>
  
  <main class="page-content">
    <!-- Page content -->
  </main>
</div>

<style>
  .page-container {
    min-height: 100vh;
    padding: var(--space-lg);
  }
</style>
```

**Add to navigation:**
```svelte
<!-- In src/lib/components/ui/Nav.svelte -->
<a href="/new-page" class="nav-item">
  New Page
</a>
```

### 8. Animation

**Available animations (from app.css):**
- `@keyframes breathing` - Slow pulse
- `@keyframes ripple` - Expanding circles
- `@keyframes sonar-ping` - Loading indicator
- `@keyframes bloom` - Success celebration

**Using animations:**
```svelte
<style>
  .animated-element {
    animation: breathing 4s ease-in-out infinite;
  }
  
  .success-state {
    animation: bloom 1s ease-out;
  }
</style>
```

### 9. Visualization

**Using Plotly:**
```svelte
<script lang="ts">
  import Plotly from 'plotly.js-dist-min';
  import { onMount } from 'svelte';
  
  let chartDiv: HTMLDivElement;
  
  onMount(() => {
    const data = [{
      x: [1, 2, 3],
      y: [2, 4, 3],
      type: 'scatter'
    }];
    
    const layout = {
      paper_bgcolor: 'transparent',
      plot_bgcolor: 'transparent',
      font: { color: '#e0e6ed' }
    };
    
    const config = {
      responsive: true,
      displayModeBar: false
    };
    
    Plotly.newPlot(chartDiv, data, layout, config);
  });
</script>

<div bind:this={chartDiv}></div>
```

### 10. Testing in Browser

**Manual testing checklist:**
- [ ] All pages load without errors
- [ ] Navigation works
- [ ] Forms submit correctly
- [ ] Data displays properly
- [ ] Filters work
- [ ] Responsive on mobile
- [ ] No console errors
- [ ] Loading states show
- [ ] Error states show
- [ ] Empty states show

**Browser console:**
```javascript
// Check stores
console.log($matterStore);

// Test API
fetch('/api/matter').then(r => r.json()).then(console.log);

// Check for errors
// Look for red text in console
```

## Common Tasks

### Update Design System Color
```css
/* In app.css */
:root {
  --bio-cyan: #00e5ff; /* Updated cyan */
}

/* All components using var(--bio-cyan) update automatically */
```

### Add New Filter Option
```svelte
<!-- In FilterBar.svelte -->
<select bind:value={newFilter}>
  <option value="">All</option>
  <option value="option1">Option 1</option>
</select>

<script>
  // Update filter logic
  $: filteredMatter = matter.filter(m => 
    !newFilter || m.field === newFilter
  );
</script>
```

### Create New Visualization
```bash
# 1. Create component
touch src/lib/components/viz/NewChart.svelte

# 2. Implement with Plotly

# 3. Add to visualize page
# Edit src/routes/visualize/+page.svelte

# 4. Test with real data
```

## Troubleshooting

**Build errors:**
```bash
# Clear cache
rm -rf .svelte-kit node_modules
npm install
npm run dev
```

**Type errors:**
```bash
# Check TypeScript
npx tsc --noEmit

# Fix reported errors
```

**Style not applying:**
```css
/* Ensure using custom properties */
color: var(--text-primary); /* ✅ */
color: #e0e6ed;            /* ❌ (hardcoded) */

/* Check specificity */
.component .element { } /* More specific */
.element { }            /* Less specific */
```

**Component not updating:**
```svelte
<!-- Use $state for reactivity -->
let count = $state(0); /* ✅ Svelte 5 */
let count = 0;         /* ❌ Not reactive */
```

## Related Commands

- `tend` - Check frontend health
- `culture` - Develop new features
- `sync` - Align with backend







