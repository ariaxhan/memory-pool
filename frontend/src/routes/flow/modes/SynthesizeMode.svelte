<script lang="ts">
  import { onMount } from 'svelte';
  import OutputCard from '$lib/components/synthesis/OutputCard.svelte';
  import HarvestModal from '$lib/components/synthesis/HarvestModal.svelte';
  import InsightsPanel from '$lib/components/synthesis/InsightsPanel.svelte';
  import SpectrumView from '$lib/components/synthesis/SpectrumView.svelte';
  import AtlasView from '$lib/components/synthesis/AtlasView.svelte';
  import { synthesis, fetchSynthesis } from '$lib/stores/synthesis';
  import { selectedMatterIds } from '$lib/stores/matter';
  import { calculateStats, createSemanticClusters } from '$lib/utils/synthesisAnalytics';
  import type { SynthesisOutput } from '$lib/stores/synthesis';

  let isLoading = $state(true);
  let showHarvestModal = $state(false);

  type ViewMode = 'gallery' | 'clusters' | 'spectrum' | 'atlas';
  let currentView = $state<ViewMode>('clusters');

  let typeFilter = $state<string | null>(null);
  let searchQuery = $state('');
  let concentrationFilter = $state<number | null>(null);
  let sourceFilter = $state<string | null>(null);

  type SortOption = 'concentration' | 'label' | 'type' | 'date';
  let sortBy = $state<SortOption>('concentration');

  const synthesisTypes = ['medicine', 'material', 'fuel', 'toxin', 'unknown'];

  onMount(async () => {
    await fetchSynthesis();
    isLoading = false;
  });

  const stats = $derived(calculateStats($synthesis));
  const clusters = $derived(createSemanticClusters($synthesis));

  const filteredSyntheses = $derived.by(() => {
    let filtered = $synthesis;

    if (typeFilter) {
      filtered = filtered.filter(s => s.type === typeFilter);
    }

    if (searchQuery.trim()) {
      const query = searchQuery.toLowerCase();
      filtered = filtered.filter(s =>
        s.label.toLowerCase().includes(query) ||
        s.description.toLowerCase().includes(query) ||
        s.application.toLowerCase().includes(query)
      );
    }

    if (concentrationFilter !== null) {
      const minConc = concentrationFilter;
      filtered = filtered.filter(s => s.concentration >= minConc);
    }

    if (sourceFilter) {
      const source = sourceFilter;
      filtered = filtered.filter(s =>
        s.derived_from.split(/[,|]/).map(id => id.trim()).includes(source)
      );
    }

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

  function getTypeColor(type: string): string {
    const colors: Record<string, string> = {
      medicine: 'var(--glow-teal)',
      material: 'var(--glow-blue)',
      fuel: 'var(--glow-amber)',
      toxin: 'var(--glow-coral)',
      unknown: 'var(--text-muted)'
    };
    return colors[type] || 'var(--text-muted)';
  }

  function clearFilters() {
    typeFilter = null;
    searchQuery = '';
    concentrationFilter = null;
    sourceFilter = null;
  }

  function handleFilterBySource(sourceId: string) {
    sourceFilter = sourceId;
    currentView = 'gallery';
  }

  const hasActiveFilters = $derived(
    typeFilter !== null ||
    searchQuery.trim() !== '' ||
    concentrationFilter !== null ||
    sourceFilter !== null
  );
</script>

<div class="synthesize-page">
  <header class="page-header">
    <div class="header-info">
      <h1>Synthesis</h1>
      <div class="header-stats">
        <span class="stat-total">{$synthesis.length} total</span>
        {#each Object.entries(stats.byType) as [type, count] (type)}
          <span class="stat-type" style="--type-color: {getTypeColor(type)}">
            {getTypeIcon(type)} {count} {type}
          </span>
        {/each}
      </div>
    </div>

    {#if $selectedMatterIds.length > 0}
      <button class="harvest-btn" onclick={() => showHarvestModal = true}>
        Harvest from {$selectedMatterIds.length}
      </button>
    {/if}
  </header>

  {#if !isLoading && $synthesis.length > 0}
    <InsightsPanel
      {stats}
      onFilterBySource={handleFilterBySource}
    />

    <div class="controls">
      <div class="controls-row">
        <div class="view-tabs">
          <button class:active={currentView === 'clusters'} onclick={() => currentView = 'clusters'}>
            Clusters
          </button>
          <button class:active={currentView === 'gallery'} onclick={() => currentView = 'gallery'}>
            Gallery
          </button>
          <button class:active={currentView === 'spectrum'} onclick={() => currentView = 'spectrum'}>
            Spectrum
          </button>
          <button class:active={currentView === 'atlas'} onclick={() => currentView = 'atlas'}>
            Atlas
          </button>
        </div>

        <div class="filter-row">
          <input
            type="text"
            class="search-input"
            placeholder="Search syntheses..."
            bind:value={searchQuery}
          />

          <select class="styled-select" bind:value={sortBy}>
            <option value="concentration">By Potency</option>
            <option value="date">By Date</option>
            <option value="label">By Name</option>
            <option value="type">By Type</option>
          </select>

          <select class="styled-select" bind:value={concentrationFilter}>
            <option value={null}>All Potency</option>
            <option value={5}>5/5 Only</option>
            <option value={4}>4/5+</option>
            <option value={3}>3/5+</option>
          </select>

          {#if hasActiveFilters}
            <button class="clear-btn" onclick={clearFilters}>Clear</button>
          {/if}
        </div>
      </div>

      {#if currentView === 'gallery' || currentView === 'clusters'}
        <div class="type-pills">
          <button class="type-pill" class:active={typeFilter === null} onclick={() => typeFilter = null}>
            All Types
          </button>
          {#each synthesisTypes as type (type)}
            <button
              class="type-pill"
              class:active={typeFilter === type}
              style="--pill-color: {getTypeColor(type)}"
              onclick={() => typeFilter = type}
            >
              {getTypeIcon(type)} {type}
            </button>
          {/each}
        </div>
      {/if}

      {#if sourceFilter}
        <div class="active-filter-badge">
          Filtering by source: <span class="filter-value">{sourceFilter}</span>
          <button class="remove-filter" onclick={() => sourceFilter = null}>×</button>
        </div>
      {/if}
    </div>

    <div class="results-bar">
      <span class="count">{filteredSyntheses.length}</span> of {$synthesis.length} syntheses
    </div>

    <div class="content">
      {#if filteredSyntheses.length === 0}
        <div class="empty-state">
          <p>No syntheses match your filters</p>
          <button onclick={clearFilters}>Clear Filters</button>
        </div>
      {:else if currentView === 'clusters'}
        <div class="clusters-view">
          {#each clusters as cluster (cluster.theme)}
            {@const clusterSyntheses = filteredSyntheses.filter(s =>
              cluster.syntheses.some(cs => cs.id === s.id)
            )}
            {#if clusterSyntheses.length > 0}
              <section class="cluster">
                <header class="cluster-header">
                  <h2 class="cluster-theme">{cluster.theme}</h2>
                  <span class="cluster-count">{clusterSyntheses.length}</span>
                </header>
                <div class="cluster-grid">
                  {#each clusterSyntheses as output (output.id)}
                    <OutputCard {output} onRelatedClick={(s) => handleFilterBySource(s.id)} />
                  {/each}
                </div>
              </section>
            {/if}
          {/each}
        </div>
      {:else if currentView === 'gallery'}
        <div class="synthesis-grid">
          {#each filteredSyntheses as output (output.id)}
            <OutputCard {output} onRelatedClick={(s) => handleFilterBySource(s.id)} />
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
      <div class="pulse"></div>
      <p>Loading syntheses...</p>
    </div>
  {:else}
    <div class="empty-state">
      <p>No syntheses yet</p>
      <p class="hint">Select memory matter and harvest to create outputs</p>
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
    gap: var(--space-4);
  }

  .page-header h1 {
    font-size: var(--text-2xl);
    font-weight: 600;
    color: var(--text-primary);
    margin-bottom: var(--space-2);
  }

  .header-stats {
    display: flex;
    flex-wrap: wrap;
    gap: var(--space-3);
    align-items: center;
  }

  .stat-total {
    font-size: var(--text-sm);
    color: var(--text-secondary);
    font-family: var(--font-mono);
  }

  .stat-type {
    font-size: var(--text-xs);
    color: var(--type-color);
    font-family: var(--font-mono);
    text-transform: capitalize;
  }

  .harvest-btn {
    padding: var(--space-2) var(--space-4);
    background: var(--glow-teal);
    border: none;
    border-radius: var(--radius-md);
    color: var(--void-0);
    font-size: var(--text-sm);
    font-weight: 500;
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
    white-space: nowrap;
  }

  .harvest-btn:hover {
    background: var(--glow-cyan);
    box-shadow: 0 0 20px -4px var(--glow-cyan);
  }

  .controls {
    display: flex;
    flex-direction: column;
    gap: var(--space-3);
    margin-bottom: var(--space-4);
  }

  .controls-row {
    display: flex;
    gap: var(--space-3);
    flex-wrap: wrap;
    align-items: center;
  }

  .view-tabs {
    display: flex;
    background: var(--void-3);
    border-radius: var(--radius-md);
    padding: 3px;
    gap: 2px;
  }

  .view-tabs button {
    padding: var(--space-2) var(--space-3);
    background: transparent;
    border: none;
    border-radius: var(--radius-sm);
    color: var(--text-secondary);
    font-size: var(--text-sm);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .view-tabs button:hover {
    color: var(--text-primary);
  }

  .view-tabs button.active {
    background: var(--void-5);
    color: var(--glow-cyan);
  }

  .filter-row {
    display: flex;
    gap: var(--space-2);
    flex: 1;
    flex-wrap: wrap;
  }

  .search-input {
    flex: 1;
    min-width: 200px;
    padding: var(--space-2) var(--space-3);
    background: var(--void-3);
    border: 1px solid var(--void-5);
    border-radius: var(--radius-md);
    color: var(--text-primary);
    font-size: var(--text-sm);
    font-family: var(--font-sans);
    transition: all var(--duration-fast) var(--ease-water);
  }

  .search-input::placeholder {
    color: var(--text-muted);
  }

  .search-input:focus {
    outline: none;
    border-color: var(--glow-cyan);
    background: var(--void-4);
  }

  .styled-select {
    padding: var(--space-2) var(--space-3);
    padding-right: var(--space-6);
    background: var(--void-3);
    border: 1px solid var(--void-5);
    border-radius: var(--radius-md);
    color: var(--text-primary);
    font-size: var(--text-sm);
    font-family: var(--font-sans);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
    appearance: none;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 12 12'%3E%3Cpath fill='%23a09a8c' d='M6 8L2 4h8z'/%3E%3C/svg%3E");
    background-repeat: no-repeat;
    background-position: right 10px center;
  }

  .styled-select:focus {
    outline: none;
    border-color: var(--glow-cyan);
    background-color: var(--void-4);
  }

  .styled-select option {
    background: var(--void-3);
    color: var(--text-primary);
    padding: var(--space-2);
  }

  .clear-btn {
    padding: var(--space-2) var(--space-3);
    background: transparent;
    border: 1px solid var(--glow-coral);
    border-radius: var(--radius-md);
    color: var(--glow-coral);
    font-size: var(--text-sm);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .clear-btn:hover {
    background: var(--glow-coral);
    color: var(--void-0);
  }

  .type-pills {
    display: flex;
    gap: var(--space-2);
    flex-wrap: wrap;
  }

  .type-pill {
    padding: var(--space-1) var(--space-3);
    background: var(--void-3);
    border: 1px solid var(--void-5);
    border-radius: var(--radius-md);
    color: var(--text-secondary);
    font-size: var(--text-sm);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
    text-transform: capitalize;
  }

  .type-pill:hover {
    background: var(--void-4);
    color: var(--text-primary);
    border-color: var(--pill-color, var(--void-5));
  }

  .type-pill.active {
    background: var(--void-5);
    color: var(--pill-color, var(--glow-cyan));
    border-color: var(--pill-color, var(--glow-cyan));
  }

  .active-filter-badge {
    display: inline-flex;
    align-items: center;
    gap: var(--space-2);
    padding: var(--space-1) var(--space-3);
    background: var(--glow-cyan);
    border-radius: var(--radius-md);
    color: var(--void-0);
    font-size: var(--text-sm);
  }

  .filter-value {
    font-family: var(--font-mono);
    font-weight: 600;
  }

  .remove-filter {
    background: none;
    border: none;
    color: var(--void-0);
    font-size: var(--text-lg);
    cursor: pointer;
    padding: 0;
    line-height: 1;
    opacity: 0.7;
    transition: opacity var(--duration-fast);
  }

  .remove-filter:hover {
    opacity: 1;
  }

  .results-bar {
    padding: var(--space-2) var(--space-3);
    background: var(--void-2);
    border-radius: var(--radius-md);
    font-size: var(--text-sm);
    color: var(--text-secondary);
    font-family: var(--font-mono);
    margin-bottom: var(--space-4);
    display: inline-block;
  }

  .results-bar .count {
    color: var(--glow-cyan);
    font-weight: 600;
  }

  .content {
    min-height: 400px;
  }

  .clusters-view {
    display: flex;
    flex-direction: column;
    gap: var(--space-8);
  }

  .cluster {
    background: var(--void-1);
    border: 1px solid var(--void-4);
    border-radius: var(--radius-lg);
    padding: var(--space-5);
  }

  .cluster-header {
    display: flex;
    align-items: center;
    gap: var(--space-3);
    margin-bottom: var(--space-4);
    padding-bottom: var(--space-3);
    border-bottom: 1px solid var(--void-4);
  }

  .cluster-theme {
    font-size: var(--text-lg);
    font-weight: 500;
    color: var(--text-primary);
    text-transform: capitalize;
  }

  .cluster-count {
    padding: var(--space-1) var(--space-2);
    background: var(--void-4);
    border-radius: var(--radius-sm);
    font-size: var(--text-xs);
    font-family: var(--font-mono);
    color: var(--glow-cyan);
  }

  .cluster-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
    gap: var(--space-3);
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
    color: var(--text-secondary);
  }

  .pulse {
    width: 48px;
    height: 48px;
    border-radius: 50%;
    border: 2px solid var(--glow-cyan);
    animation: pulse 2s ease-out infinite;
    margin-bottom: var(--space-4);
  }

  @keyframes pulse {
    0% { transform: scale(1); opacity: 1; }
    100% { transform: scale(1.5); opacity: 0; }
  }

  .empty-state p {
    margin-bottom: var(--space-2);
  }

  .empty-state .hint {
    color: var(--text-muted);
    font-size: var(--text-sm);
  }

  .empty-state button {
    margin-top: var(--space-4);
    padding: var(--space-2) var(--space-4);
    background: var(--void-4);
    border: 1px solid var(--void-5);
    border-radius: var(--radius-md);
    color: var(--text-primary);
    font-size: var(--text-sm);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .empty-state button:hover {
    background: var(--void-5);
    border-color: var(--glow-cyan);
    color: var(--glow-cyan);
  }

  @media (max-width: 768px) {
    .page-header {
      flex-direction: column;
    }

    .controls-row {
      flex-direction: column;
      align-items: stretch;
    }

    .view-tabs {
      width: 100%;
      justify-content: space-between;
    }

    .filter-row {
      flex-direction: column;
    }

    .search-input {
      width: 100%;
    }

    .synthesis-grid,
    .cluster-grid {
      grid-template-columns: 1fr;
    }
  }
</style>
