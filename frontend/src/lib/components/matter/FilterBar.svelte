<script lang="ts">
  import type { MatterFilters } from '$lib/stores/matter';
  import { selectedMatterIds, selectAllMatter, clearMatterSelection, matter } from '$lib/stores/matter';
  import { api } from '$lib/api/client';

  let {
    filters,
    onFilterChange,
    onSemanticResults
  }: {
    filters: MatterFilters;
    onFilterChange: (filters: MatterFilters) => void;
    onSemanticResults?: (results: any[]) => void;
  } = $props();

  let searchValue = $state(filters.search || '');
  let showAdvanced = $state(false);
  let debounceTimer: ReturnType<typeof setTimeout>;
  let searchMode = $state<'auto' | 'keyword' | 'semantic'>('auto');
  let isSearching = $state(false);
  let lastSearchWasSemantic = $state(false);

  const layers = ['work', 'self', 'relational', 'environmental', 'financial'];
  const decayStates = ['fresh', 'composting', 'inert'];

  // Dynamically extract unique source types from the matter data
  const sourceTypes = $derived(
    Array.from(new Set($matter.map(m => m.source_type)))
      .filter(Boolean)
      .sort()
  );

  // Heuristics for detecting semantic queries
  function isSemanticQuery(query: string): boolean {
    if (!query || query.length < 3) return false;
    const trimmed = query.trim().toLowerCase();

    // Question words suggest semantic search
    const questionWords = /^(what|how|why|when|where|who|which|tell|show|find|describe|similar|like|about|remember|times|moments|feelings?|felt)/i;
    if (questionWords.test(trimmed)) return true;

    // Special search operators suggest keyword search
    const hasSpecialOps = /["|*+?:@#]/;
    if (hasSpecialOps.test(query)) return false;

    // Multi-word phrases (4+ words) suggest semantic
    const wordCount = trimmed.split(/\s+/).length;
    if (wordCount >= 4) return true;

    // Short queries default to keyword
    return false;
  }

  async function handleSearch() {
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(async () => {
      if (!searchValue.trim()) {
        lastSearchWasSemantic = false;
        onFilterChange({ ...filters, search: undefined });
        return;
      }

      const useSemantic =
        searchMode === 'semantic' ||
        (searchMode === 'auto' && isSemanticQuery(searchValue));

      if (useSemantic && onSemanticResults) {
        // Use semantic search
        isSearching = true;
        lastSearchWasSemantic = true;
        try {
          const results = await api.semanticSearch(searchValue, {
            limit: 50,
            layer: filters.layer
          });
          onSemanticResults(results.results);
        } catch (e) {
          // Fallback to keyword search on error
          lastSearchWasSemantic = false;
          onFilterChange({ ...filters, search: searchValue });
        } finally {
          isSearching = false;
        }
      } else {
        // Use keyword search
        lastSearchWasSemantic = false;
        onFilterChange({ ...filters, search: searchValue });
      }
    }, 300);
  }

  function cycleSearchMode() {
    if (searchMode === 'auto') searchMode = 'keyword';
    else if (searchMode === 'keyword') searchMode = 'semantic';
    else searchMode = 'auto';
    // Re-trigger search with new mode
    if (searchValue.trim()) handleSearch();
  }

  const searchModeLabel = $derived(
    searchMode === 'auto' ? 'A' :
    searchMode === 'keyword' ? 'K' : 'S'
  );

  const searchModeTooltip = $derived(
    searchMode === 'auto' ? 'Auto-detect (question = semantic, short = keyword)' :
    searchMode === 'keyword' ? 'Keyword search (exact matches)' :
    'Semantic search (find by meaning)'
  );

  function handleLayerChange(layer: string) {
    onFilterChange({
      ...filters,
      layer: filters.layer === layer ? undefined : layer
    });
  }

  function handleSourceChange(e: Event) {
    const value = (e.target as HTMLSelectElement).value;
    onFilterChange({ ...filters, source: value || undefined });
  }

  function handleDecayChange(e: Event) {
    const value = (e.target as HTMLSelectElement).value;
    onFilterChange({ ...filters, decay: value || undefined });
  }

  function handleToxicityChange(min: number, max: number) {
    onFilterChange({
      ...filters,
      min_toxicity: min > 0 ? min : undefined,
      max_toxicity: max < 5 ? max : undefined
    });
  }

  function handleSortChange(e: Event) {
    const value = (e.target as HTMLSelectElement).value;
    const [sort_by, sort_order] = value.split(':');
    onFilterChange({ ...filters, sort_by, sort_order: sort_order as 'asc' | 'desc' });
  }

  function clearFilters() {
    searchValue = '';
    onFilterChange({});
  }

  const hasActiveFilters = $derived(
    filters.search || filters.layer || filters.source || filters.decay ||
    filters.min_toxicity || filters.max_toxicity ||
    filters.min_nutrient || filters.max_nutrient
  );
</script>

<div class="filter-bar">
  <div class="filter-row">
    <!-- Search with unified semantic/keyword mode -->
    <div class="search-field" class:semantic-active={lastSearchWasSemantic}>
      <span class="search-icon">
        {#if isSearching}
          <span class="loading-dot"></span>
        {:else}
          ⌕
        {/if}
      </span>
      <input
        type="text"
        placeholder={searchMode === 'semantic' ? 'Ask a question...' : 'Search content...'}
        bind:value={searchValue}
        oninput={handleSearch}
      />
      <button
        class="search-mode-toggle"
        onclick={cycleSearchMode}
        title={searchModeTooltip}
      >
        {searchModeLabel}
      </button>
      {#if lastSearchWasSemantic}
        <span class="semantic-badge">semantic</span>
      {/if}
    </div>

    <!-- Quick layer filters -->
    <div class="layer-filters">
      {#each layers as layer}
        <button
          class="layer-button"
          class:active={filters.layer === layer}
          onclick={() => handleLayerChange(layer)}
        >
          {layer}
        </button>
      {/each}
    </div>

    <!-- Sort -->
    <select class="sort-select" onchange={handleSortChange}>
      <option value="timestamp_actual:desc">Newest first</option>
      <option value="timestamp_actual:asc">Oldest first</option>
      <option value="toxicity:desc">Highest toxicity</option>
      <option value="toxicity:asc">Lowest toxicity</option>
      <option value="nutrient_density:desc">Highest nutrient</option>
      <option value="nutrient_density:asc">Lowest nutrient</option>
    </select>

    <!-- Advanced toggle -->
    <button
      class="advanced-toggle"
      class:active={showAdvanced}
      onclick={() => showAdvanced = !showAdvanced}
    >
      Filters {showAdvanced ? '▴' : '▾'}
    </button>

    {#if hasActiveFilters}
      <button class="clear-filters" onclick={clearFilters}>
        Clear
      </button>
    {/if}
  </div>

  <!-- Selection bar -->
  {#if $selectedMatterIds.length > 0}
    <div class="selection-bar">
      <span class="selection-count">
        {$selectedMatterIds.length} selected
      </span>
      <button class="selection-action" onclick={selectAllMatter}>
        Select all ({$matter.length})
      </button>
      <button class="selection-action" onclick={clearMatterSelection}>
        Clear selection
      </button>
      <a href="/synthesize" class="selection-action primary">
        Synthesize →
      </a>
    </div>
  {/if}

  <!-- Advanced filters -->
  {#if showAdvanced}
    <div class="advanced-filters animate-fade-in">
      <div class="filter-group">
        <label>Source Type</label>
        <select onchange={handleSourceChange} value={filters.source || ''}>
          <option value="">Any</option>
          {#each sourceTypes as source}
            <option value={source}>{source}</option>
          {/each}
        </select>
      </div>

      <div class="filter-group">
        <label>Decay State</label>
        <select onchange={handleDecayChange} value={filters.decay || ''}>
          <option value="">Any</option>
          {#each decayStates as state}
            <option value={state}>{state}</option>
          {/each}
        </select>
      </div>

      <div class="filter-group">
        <label>Toxicity Range</label>
        <div class="range-inputs">
          <input
            type="number"
            min="0"
            max="5"
            placeholder="Min"
            value={filters.min_toxicity || ''}
            onchange={(e) => handleToxicityChange(
              Number((e.target as HTMLInputElement).value),
              filters.max_toxicity || 5
            )}
          />
          <span>–</span>
          <input
            type="number"
            min="0"
            max="5"
            placeholder="Max"
            value={filters.max_toxicity || ''}
            onchange={(e) => handleToxicityChange(
              filters.min_toxicity || 0,
              Number((e.target as HTMLInputElement).value)
            )}
          />
        </div>
      </div>

      <div class="filter-group">
        <label>Date Range</label>
        <div class="range-inputs">
          <input
            type="date"
            value={filters.after || ''}
            onchange={(e) => onFilterChange({
              ...filters,
              after: (e.target as HTMLInputElement).value || undefined
            })}
          />
          <span>–</span>
          <input
            type="date"
            value={filters.before || ''}
            onchange={(e) => onFilterChange({
              ...filters,
              before: (e.target as HTMLInputElement).value || undefined
            })}
          />
        </div>
      </div>
    </div>
  {/if}
</div>

<style>
  .filter-bar {
    display: flex;
    flex-direction: column;
    gap: var(--space-3);
    margin-bottom: var(--space-4);
  }

  .filter-row {
    display: flex;
    align-items: center;
    gap: var(--space-3);
    flex-wrap: wrap;
  }

  .search-field {
    position: relative;
    flex: 1;
    min-width: 200px;
    max-width: 350px;
  }

  .search-icon {
    position: absolute;
    left: var(--space-3);
    top: 50%;
    transform: translateY(-50%);
    color: var(--text-muted);
    font-size: var(--text-sm);
  }

  .search-field input {
    width: 100%;
    padding: var(--space-2) var(--space-10) var(--space-2) var(--space-8);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-primary);
    font-size: var(--text-sm);
  }

  .search-field input:focus {
    outline: none;
    border-color: var(--glow-cyan);
  }

  .search-field.semantic-active input {
    border-color: var(--glow-violet);
  }

  .search-mode-toggle {
    position: absolute;
    right: var(--space-2);
    top: 50%;
    transform: translateY(-50%);
    padding: var(--space-1) var(--space-2);
    background: var(--surface-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    color: var(--text-muted);
    font-size: 10px;
    font-weight: 600;
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .search-mode-toggle:hover {
    background: var(--surface-3);
    color: var(--text-primary);
  }

  .semantic-badge {
    position: absolute;
    right: var(--space-10);
    top: 50%;
    transform: translateY(-50%);
    padding: 2px 6px;
    background: var(--glow-violet);
    color: var(--void-0);
    font-size: 9px;
    font-weight: 500;
    border-radius: var(--radius-sm);
    text-transform: uppercase;
    letter-spacing: 0.05em;
  }

  .loading-dot {
    display: inline-block;
    width: 8px;
    height: 8px;
    background: var(--glow-cyan);
    border-radius: 50%;
    animation: pulse 1s infinite;
  }

  @keyframes pulse {
    0%, 100% { opacity: 0.4; }
    50% { opacity: 1; }
  }

  .layer-filters {
    display: flex;
    gap: var(--space-1);
  }

  .layer-button {
    padding: var(--space-1) var(--space-3);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-secondary);
    font-size: var(--text-xs);
    text-transform: capitalize;
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .layer-button:hover {
    background: var(--surface-2);
    color: var(--text-primary);
  }

  .layer-button.active {
    background: var(--glow-cyan);
    border-color: var(--glow-cyan);
    color: var(--void-0);
  }

  .sort-select {
    padding: var(--space-2) var(--space-3);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-secondary);
    font-size: var(--text-xs);
    cursor: pointer;
  }

  .advanced-toggle {
    padding: var(--space-2) var(--space-3);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-secondary);
    font-size: var(--text-xs);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .advanced-toggle.active {
    background: var(--surface-2);
    color: var(--text-primary);
  }

  .clear-filters {
    padding: var(--space-2) var(--space-3);
    background: none;
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--glow-coral);
    font-size: var(--text-xs);
    cursor: pointer;
  }

  .selection-bar {
    display: flex;
    align-items: center;
    gap: var(--space-3);
    padding: var(--space-2) var(--space-3);
    background: rgba(92, 207, 230, 0.1);
    border: 1px solid rgba(92, 207, 230, 0.3);
    border-radius: var(--radius-md);
  }

  .selection-count {
    font-size: var(--text-sm);
    color: var(--glow-cyan);
    font-weight: 500;
  }

  .selection-action {
    padding: var(--space-1) var(--space-2);
    background: none;
    border: none;
    color: var(--text-secondary);
    font-size: var(--text-xs);
    cursor: pointer;
    text-decoration: none;
  }

  .selection-action:hover {
    color: var(--text-primary);
  }

  .selection-action.primary {
    background: var(--glow-teal);
    color: var(--void-0);
    padding: var(--space-1) var(--space-3);
    border-radius: var(--radius-sm);
    font-weight: 500;
  }

  .advanced-filters {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: var(--space-4);
    padding: var(--space-4);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
  }

  .filter-group {
    display: flex;
    flex-direction: column;
    gap: var(--space-2);
  }

  .filter-group label {
    font-size: var(--text-xs);
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
  }

  .filter-group select,
  .filter-group input {
    padding: var(--space-2);
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    color: var(--text-primary);
    font-size: var(--text-sm);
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
    color: var(--text-muted);
  }

  @media (max-width: 768px) {
    .layer-filters {
      display: none;
    }
  }
</style>
