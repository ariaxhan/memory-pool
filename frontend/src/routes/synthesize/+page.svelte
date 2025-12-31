<script lang="ts">
  import { onMount } from 'svelte';
  import OutputCard from '$lib/components/synthesis/OutputCard.svelte';
  import HarvestModal from '$lib/components/synthesis/HarvestModal.svelte';
  import InsightsPanel from '$lib/components/synthesis/InsightsPanel.svelte';
  import SpectrumView from '$lib/components/synthesis/SpectrumView.svelte';
  import AtlasView from '$lib/components/synthesis/AtlasView.svelte';
  import { synthesis, fetchSynthesis } from '$lib/stores/synthesis';
  import { selectedMatterIds } from '$lib/stores/matter';
  import { calculateStats, findRelatedSyntheses } from '$lib/utils/synthesisAnalytics';
  import type { SynthesisOutput } from '$lib/stores/synthesis';

  let isLoading = $state(true);
  let showHarvestModal = $state(false);
  
  // View state
  type ViewMode = 'gallery' | 'spectrum' | 'atlas';
  let currentView = $state<ViewMode>('gallery');
  
  // Filter state
  let typeFilter = $state<string | null>(null);
  let searchQuery = $state('');
  let concentrationFilter = $state<number | null>(null);
  let sourceFilter = $state<string | null>(null);
  let keywordFilter = $state<string | null>(null);
  
  // Sort state
  type SortOption = 'concentration' | 'label' | 'type' | 'date';
  let sortBy = $state<SortOption>('concentration');

  const synthesisTypes = ['medicine', 'material', 'fuel', 'toxin', 'unknown'];

  onMount(async () => {
    await fetchSynthesis();
    isLoading = false;
  });

  // Calculate statistics
  const stats = $derived(calculateStats($synthesis));

  // Filter and sort syntheses
  const filteredSyntheses = $derived.by(() => {
    let filtered = $synthesis;

    // Type filter
    if (typeFilter) {
      filtered = filtered.filter(s => s.type === typeFilter);
    }

    // Search query
    if (searchQuery.trim()) {
      const query = searchQuery.toLowerCase();
      filtered = filtered.filter(s =>
        s.label.toLowerCase().includes(query) ||
        s.description.toLowerCase().includes(query) ||
        s.application.toLowerCase().includes(query)
      );
    }

    // Concentration filter
    if (concentrationFilter !== null) {
      filtered = filtered.filter(s => s.concentration >= concentrationFilter);
    }

    // Source filter
    if (sourceFilter) {
      filtered = filtered.filter(s =>
        s.derived_from.split(/[,|]/).map(id => id.trim()).includes(sourceFilter)
      );
    }

    // Keyword filter
    if (keywordFilter) {
      const keyword = keywordFilter.toLowerCase();
      filtered = filtered.filter(s =>
        s.label.toLowerCase().includes(keyword) ||
        s.description.toLowerCase().includes(keyword)
      );
    }

    // Sort
    filtered = [...filtered].sort((a, b) => {
      switch (sortBy) {
        case 'concentration':
          return b.concentration - a.concentration;
        case 'label':
          return a.label.localeCompare(b.label);
        case 'type':
          return a.type.localeCompare(b.type);
        case 'date':
          return new Date(b.harvest_date).getTime() - new Date(a.harvest_date).getTime();
        default:
          return 0;
      }
    });

    return filtered;
  });

  function getTypeIcon(type: string): string {
    const icons: Record<string, string> = {
      medicine: '✦',
      material: '◆',
      fuel: '◈',
      toxin: '◇',
      unknown: '○'
    };
    return icons[type] || '○';
  }

  function clearFilters() {
    typeFilter = null;
    searchQuery = '';
    concentrationFilter = null;
    sourceFilter = null;
    keywordFilter = null;
  }

  function handleFilterBySource(sourceId: string) {
    sourceFilter = sourceId;
    currentView = 'gallery';
  }

  function handleFilterByKeyword(keyword: string) {
    keywordFilter = keyword;
    currentView = 'gallery';
  }

  function handleShowRelated(synthesis: SynthesisOutput) {
    // Find related syntheses and show them
    // We'll use source filter to show related items
    const sources = synthesis.derived_from.split(/[,|]/).map(id => id.trim());
    if (sources.length > 0) {
      sourceFilter = sources[0];
      currentView = 'gallery';
    }
  }

  const hasActiveFilters = $derived(
    typeFilter !== null ||
    searchQuery.trim() !== '' ||
    concentrationFilter !== null ||
    sourceFilter !== null ||
    keywordFilter !== null
  );
</script>

<div class="synthesize-page animate-fade-in">
  <header class="page-header">
    <div class="header-content">
      <h1>Synthesis Observatory</h1>
      <p class="muted">Explore the topology of your patterns</p>
    </div>

    {#if $selectedMatterIds.length > 0}
      <button class="harvest-button" onclick={() => showHarvestModal = true}>
        <span class="button-icon">◇</span>
        Harvest from {$selectedMatterIds.length} selected
      </button>
    {/if}
  </header>

  {#if !isLoading && $synthesis.length > 0}
    <!-- Insights Panel -->
    <InsightsPanel
      {stats}
      onFilterBySource={handleFilterBySource}
      onFilterByKeyword={handleFilterByKeyword}
    />

    <!-- View Switcher and Controls -->
    <div class="controls-section">
      <!-- View Tabs -->
      <div class="view-tabs">
        <button
          class="view-tab"
          class:active={currentView === 'gallery'}
          onclick={() => currentView = 'gallery'}
        >
          <span>◫</span>
          Gallery
        </button>
        <button
          class="view-tab"
          class:active={currentView === 'spectrum'}
          onclick={() => currentView = 'spectrum'}
        >
          <span>◈</span>
          Spectrum
        </button>
        <button
          class="view-tab"
          class:active={currentView === 'atlas'}
          onclick={() => currentView = 'atlas'}
        >
          <span>◆</span>
          Atlas
        </button>
      </div>

      <!-- Search and Filters -->
      <div class="filter-controls">
        <input
          type="text"
          class="search-input"
          placeholder="Search syntheses..."
          bind:value={searchQuery}
        />

        <select class="sort-select" bind:value={sortBy}>
          <option value="concentration">Sort by Concentration</option>
          <option value="label">Sort by Label</option>
          <option value="type">Sort by Type</option>
          <option value="date">Sort by Date</option>
        </select>

        <select
          class="concentration-select"
          bind:value={concentrationFilter}
        >
          <option value={null}>All Concentrations</option>
          <option value={5}>5/5 Only</option>
          <option value={4}>4/5+</option>
          <option value={3}>3/5+</option>
        </select>

        {#if hasActiveFilters}
          <button class="clear-filters" onclick={clearFilters}>
            Clear Filters
          </button>
        {/if}
      </div>

      <!-- Type Filters (for gallery view) -->
      {#if currentView === 'gallery'}
        <div class="type-filters">
          <button
            class="type-filter"
            class:active={typeFilter === null}
            onclick={() => typeFilter = null}
          >
            All
          </button>
          {#each synthesisTypes as type (type)}
            <button
              class="type-filter"
              class:active={typeFilter === type}
              onclick={() => typeFilter = type}
            >
              <span class="filter-icon">{getTypeIcon(type)}</span>
              {type}
            </button>
          {/each}
        </div>
      {/if}

      <!-- Active Filters Display -->
      {#if hasActiveFilters}
        <div class="active-filters">
          {#if sourceFilter}
            <span class="filter-badge">
              Source: {sourceFilter}
              <button onclick={() => sourceFilter = null}>×</button>
            </span>
          {/if}
          {#if keywordFilter}
            <span class="filter-badge">
              Keyword: {keywordFilter}
              <button onclick={() => keywordFilter = null}>×</button>
            </span>
          {/if}
        </div>
      {/if}
    </div>

    <!-- Results Count -->
    <div class="results-info">
      <span class="results-count">
        {filteredSyntheses.length} of {$synthesis.length} syntheses
      </span>
    </div>

    <!-- Main Content Area -->
    <div class="content-area">
      {#if filteredSyntheses.length === 0}
        <div class="empty-state">
          <span class="empty-icon">◇</span>
          <h3>No syntheses match your filters</h3>
          <p class="muted">Try adjusting your search or filters</p>
          <button class="clear-button" onclick={clearFilters}>
            Clear All Filters
          </button>
        </div>
      {:else if currentView === 'gallery'}
        <div class="synthesis-grid">
          {#each filteredSyntheses as output (output.id)}
            <OutputCard {output} onRelatedClick={handleShowRelated} />
          {/each}
        </div>
      {:else if currentView === 'spectrum'}
        <SpectrumView syntheses={filteredSyntheses} />
      {:else if currentView === 'atlas'}
        <AtlasView syntheses={filteredSyntheses} />
      {/if}
    </div>
  {:else if isLoading}
    <div class="loading-state">
      <div class="sonar-ping"></div>
      <p class="muted">Retrieving synthesis outputs...</p>
    </div>
  {:else}
    <div class="empty-state">
      <span class="empty-icon">◇</span>
      <h3>Nothing harvested yet</h3>
      <p class="muted">Select memory matter and synthesize to create outputs</p>
    </div>
  {/if}
</div>

{#if showHarvestModal}
  <HarvestModal
    selectedIds={$selectedMatterIds}
    onClose={() => showHarvestModal = false}
    onSuccess={() => {
      showHarvestModal = false;
      fetchSynthesis();
    }}
  />
{/if}

<style>
  .synthesize-page {
    max-width: 1400px;
    margin: 0 auto;
  }

  .page-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: var(--space-6);
  }

  .header-content h1 {
    margin-bottom: var(--space-2);
  }

  .harvest-button {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    padding: var(--space-3) var(--space-5);
    background: var(--glow-teal);
    border: none;
    border-radius: var(--radius-md);
    color: var(--void-0);
    font-weight: 500;
    cursor: pointer;
    transition: all var(--duration-normal) var(--ease-water);
  }

  .harvest-button:hover {
    background: var(--glow-cyan);
    box-shadow: var(--shadow-glow-md) var(--glow-cyan);
  }

  .button-icon {
    font-size: var(--text-lg);
  }

  .controls-section {
    margin-bottom: var(--space-6);
    display: flex;
    flex-direction: column;
    gap: var(--space-4);
  }

  .view-tabs {
    display: flex;
    gap: var(--space-2);
    background: var(--surface-1);
    padding: var(--space-2);
    border-radius: var(--radius-lg);
    border: 1px solid var(--border-subtle);
  }

  .view-tab {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    padding: var(--space-2) var(--space-4);
    background: transparent;
    border: none;
    border-radius: var(--radius-md);
    color: var(--text-secondary);
    font-size: var(--text-sm);
    font-weight: 500;
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .view-tab:hover {
    background: var(--surface-2);
    color: var(--text-primary);
  }

  .view-tab.active {
    background: var(--surface-3);
    color: var(--glow-cyan);
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
  }

  .view-tab span {
    font-size: var(--text-lg);
  }

  .filter-controls {
    display: flex;
    gap: var(--space-3);
    flex-wrap: wrap;
  }

  .search-input,
  .sort-select,
  .concentration-select {
    padding: var(--space-2) var(--space-3);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-primary);
    font-size: var(--text-sm);
    transition: all var(--duration-fast) var(--ease-water);
  }

  .search-input {
    flex: 1;
    min-width: 200px;
  }

  .search-input:focus,
  .sort-select:focus,
  .concentration-select:focus {
    outline: none;
    border-color: var(--glow-cyan);
    box-shadow: 0 0 0 2px rgba(0, 255, 255, 0.1);
  }

  .clear-filters {
    padding: var(--space-2) var(--space-3);
    background: var(--surface-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-secondary);
    font-size: var(--text-sm);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .clear-filters:hover {
    background: var(--surface-3);
    color: var(--danger);
    border-color: var(--danger);
  }

  .type-filters {
    display: flex;
    gap: var(--space-2);
    flex-wrap: wrap;
  }

  .type-filter {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    padding: var(--space-2) var(--space-4);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-secondary);
    font-size: var(--text-sm);
    cursor: pointer;
    transition: all var(--duration-normal) var(--ease-water);
    text-transform: capitalize;
  }

  .type-filter:hover {
    background: var(--surface-2);
    color: var(--text-primary);
  }

  .type-filter.active {
    background: var(--surface-3);
    border-color: var(--glow-cyan);
    color: var(--glow-cyan);
  }

  .filter-icon {
    font-size: var(--text-base);
  }

  .active-filters {
    display: flex;
    gap: var(--space-2);
    flex-wrap: wrap;
  }

  .filter-badge {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    padding: var(--space-1) var(--space-3);
    background: var(--glow-cyan);
    color: var(--void-0);
    border-radius: var(--radius-md);
    font-size: var(--text-sm);
    font-weight: 500;
  }

  .filter-badge button {
    background: none;
    border: none;
    color: var(--void-0);
    font-size: var(--text-lg);
    cursor: pointer;
    padding: 0;
    line-height: 1;
    opacity: 0.8;
    transition: opacity var(--duration-fast);
  }

  .filter-badge button:hover {
    opacity: 1;
  }

  .results-info {
    margin-bottom: var(--space-4);
    padding: var(--space-2) var(--space-3);
    background: var(--surface-1);
    border-radius: var(--radius-md);
    border: 1px solid var(--border-subtle);
  }

  .results-count {
    font-size: var(--text-sm);
    color: var(--text-secondary);
    font-family: var(--font-mono);
  }

  .content-area {
    min-height: 400px;
  }

  .synthesis-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
    gap: var(--space-4);
  }

  .loading-state,
  .empty-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: var(--space-16);
    text-align: center;
  }

  .sonar-ping {
    width: 60px;
    height: 60px;
    border-radius: 50%;
    border: 2px solid var(--glow-cyan);
    animation: sonar-ping 2s var(--ease-out) infinite;
    margin-bottom: var(--space-4);
  }

  .empty-icon {
    font-size: 48px;
    color: var(--text-ghost);
    margin-bottom: var(--space-4);
  }

  .empty-state h3 {
    margin-bottom: var(--space-2);
    color: var(--text-secondary);
  }

  .clear-button {
    margin-top: var(--space-4);
    padding: var(--space-2) var(--space-4);
    background: var(--surface-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-primary);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .clear-button:hover {
    background: var(--surface-3);
    border-color: var(--glow-cyan);
    color: var(--glow-cyan);
  }

  /* Responsive */
  @media (max-width: 768px) {
    .page-header {
      flex-direction: column;
      gap: var(--space-4);
    }

    .synthesis-grid {
      grid-template-columns: 1fr;
    }

    .filter-controls {
      flex-direction: column;
    }

    .search-input {
      width: 100%;
    }
  }
</style>
