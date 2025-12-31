<script lang="ts">
  import { vizFilters, clearVizFilters, updateVizFilters, type VizFilters } from '$lib/stores/vizFilters';
  import { get } from 'svelte/store';

  let filters = $state<VizFilters>(get(vizFilters));
  let showFilters = $state(false);

  const layers = ['work', 'self', 'relational', 'environmental', 'financial'];
  const decayStates = ['fresh', 'composting', 'inert'];

  function handleLayerToggle(layer: string) {
    const newLayer = filters.layer === layer ? undefined : layer;
    filters = { ...filters, layer: newLayer };
    updateVizFilters({ layer: newLayer });
  }

  function handleDateChange(field: 'after' | 'before', value: string) {
    filters = { ...filters, [field]: value || undefined };
    updateVizFilters({ [field]: value || undefined });
  }

  function handleRangeChange(field: keyof VizFilters, value: number | undefined) {
    filters = { ...filters, [field]: value };
    updateVizFilters({ [field]: value });
  }

  function handleDecayChange(value: string) {
    const newDecay = value || undefined;
    filters = { ...filters, decayState: newDecay };
    updateVizFilters({ decayState: newDecay });
  }

  function handlePatternSearch(value: string) {
    const pattern = value || undefined;
    filters = { ...filters, searchPattern: pattern };
    updateVizFilters({ searchPattern: pattern });
  }

  function handleClear() {
    filters = {};
    clearVizFilters();
  }

  const hasActiveFilters = $derived(
    filters.after || filters.before || filters.layer ||
    filters.minToxicity !== undefined || filters.maxToxicity !== undefined ||
    filters.minNutrient !== undefined || filters.maxNutrient !== undefined ||
    filters.decayState || filters.searchPattern
  );

  // Sync with store changes
  vizFilters.subscribe(value => {
    filters = value;
  });
</script>

<div class="viz-filter-bar">
  <div class="filter-header">
    <div class="filter-controls">
      <!-- Quick layer filters -->
      <div class="layer-buttons">
        {#each layers as layer}
          <button
            class="layer-btn"
            class:active={filters.layer === layer}
            onclick={() => handleLayerToggle(layer)}
          >
            {layer}
          </button>
        {/each}
      </div>

      <button
        class="toggle-filters-btn"
        class:active={showFilters}
        onclick={() => showFilters = !showFilters}
      >
        Filters {showFilters ? '▴' : '▾'}
      </button>

      {#if hasActiveFilters}
        <button class="clear-btn" onclick={handleClear}>
          Clear
        </button>
      {/if}
    </div>
  </div>

  {#if showFilters}
    <div class="filter-panel animate-fade-in">
      <div class="filter-grid">
        <!-- Date Range -->
        <div class="filter-group">
          <label>Date Range</label>
          <div class="range-inputs">
            <input
              type="date"
              value={filters.after || ''}
              onchange={(e) => handleDateChange('after', (e.target as HTMLInputElement).value)}
            />
            <span>—</span>
            <input
              type="date"
              value={filters.before || ''}
              onchange={(e) => handleDateChange('before', (e.target as HTMLInputElement).value)}
            />
          </div>
        </div>

        <!-- Toxicity Range -->
        <div class="filter-group">
          <label>Toxicity Range</label>
          <div class="range-inputs">
            <input
              type="number"
              min="0"
              max="5"
              step="0.5"
              placeholder="Min"
              value={filters.minToxicity ?? ''}
              onchange={(e) => {
                const val = (e.target as HTMLInputElement).value;
                handleRangeChange('minToxicity', val ? Number(val) : undefined);
              }}
            />
            <span>—</span>
            <input
              type="number"
              min="0"
              max="5"
              step="0.5"
              placeholder="Max"
              value={filters.maxToxicity ?? ''}
              onchange={(e) => {
                const val = (e.target as HTMLInputElement).value;
                handleRangeChange('maxToxicity', val ? Number(val) : undefined);
              }}
            />
          </div>
        </div>

        <!-- Nutrient Range -->
        <div class="filter-group">
          <label>Nutrient Range</label>
          <div class="range-inputs">
            <input
              type="number"
              min="0"
              max="5"
              step="0.5"
              placeholder="Min"
              value={filters.minNutrient ?? ''}
              onchange={(e) => {
                const val = (e.target as HTMLInputElement).value;
                handleRangeChange('minNutrient', val ? Number(val) : undefined);
              }}
            />
            <span>—</span>
            <input
              type="number"
              min="0"
              max="5"
              step="0.5"
              placeholder="Max"
              value={filters.maxNutrient ?? ''}
              onchange={(e) => {
                const val = (e.target as HTMLInputElement).value;
                handleRangeChange('maxNutrient', val ? Number(val) : undefined);
              }}
            />
          </div>
        </div>

        <!-- Decay State -->
        <div class="filter-group">
          <label>Decay State</label>
          <select
            value={filters.decayState || ''}
            onchange={(e) => handleDecayChange((e.target as HTMLSelectElement).value)}
          >
            <option value="">All</option>
            {#each decayStates as state}
              <option value={state}>{state}</option>
            {/each}
          </select>
        </div>

        <!-- Pattern/Tag Search -->
        <div class="filter-group">
          <label>Search Patterns/Tags</label>
          <input
            type="text"
            placeholder="pattern:family, work..."
            value={filters.searchPattern || ''}
            oninput={(e) => handlePatternSearch((e.target as HTMLInputElement).value)}
          />
        </div>
      </div>
    </div>
  {/if}
</div>

<style>
  .viz-filter-bar {
    margin-bottom: var(--space-6);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    overflow: hidden;
  }

  .filter-header {
    padding: var(--space-3);
  }

  .filter-controls {
    display: flex;
    align-items: center;
    gap: var(--space-3);
    flex-wrap: wrap;
  }

  .layer-buttons {
    display: flex;
    gap: var(--space-1);
    flex-wrap: wrap;
  }

  .layer-btn {
    padding: var(--space-1) var(--space-3);
    background: var(--void-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    color: var(--text-secondary);
    font-size: var(--text-xs);
    text-transform: capitalize;
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .layer-btn:hover {
    background: var(--surface-2);
    color: var(--text-primary);
  }

  .layer-btn.active {
    background: var(--glow-cyan);
    border-color: var(--glow-cyan);
    color: var(--void-0);
  }

  .toggle-filters-btn {
    padding: var(--space-2) var(--space-3);
    background: var(--void-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    color: var(--text-secondary);
    font-size: var(--text-xs);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .toggle-filters-btn:hover,
  .toggle-filters-btn.active {
    background: var(--surface-2);
    color: var(--text-primary);
  }

  .clear-btn {
    padding: var(--space-2) var(--space-3);
    background: none;
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    color: var(--glow-coral);
    font-size: var(--text-xs);
    cursor: pointer;
  }

  .clear-btn:hover {
    background: rgba(230, 89, 89, 0.1);
  }

  .filter-panel {
    padding: var(--space-4);
    background: var(--void-2);
    border-top: 1px solid var(--border-subtle);
  }

  .filter-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: var(--space-4);
  }

  .filter-group {
    display: flex;
    flex-direction: column;
    gap: var(--space-2);
  }

  .filter-group label {
    font-size: var(--text-xs);
    color: var(--text-secondary);
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
    font-weight: 500;
  }

  .filter-group input,
  .filter-group select {
    padding: var(--space-2);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    color: var(--text-primary);
    font-size: var(--text-sm);
  }

  .filter-group input:focus,
  .filter-group select:focus {
    outline: none;
    border-color: var(--glow-cyan);
  }

  .range-inputs {
    display: flex;
    align-items: center;
    gap: var(--space-2);
  }

  .range-inputs input {
    flex: 1;
    min-width: 0;
  }

  .range-inputs span {
    color: var(--text-ghost);
    font-size: var(--text-xs);
  }

  @media (max-width: 768px) {
    .layer-buttons {
      width: 100%;
    }

    .filter-grid {
      grid-template-columns: 1fr;
    }
  }
</style>
