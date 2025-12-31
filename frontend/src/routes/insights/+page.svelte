<script lang="ts">
  import { onMount } from 'svelte';
  import { api } from '$lib/api/client';
  import { fetchPoolInsights } from '$lib/stores/pool';

  interface Insight {
    id: string;
    timestamp: string;
    insight_type: string;
    content: string;
    pool_health: string;
    matter_count: number;
    synthesis_count: number;
    avg_toxicity: number;
    avg_nutrient: number;
  }

  let insights: Insight[] = $state([]);
  let filteredInsights: Insight[] = $state([]);
  let loading = $state(true);
  let generating = $state(false);
  let searchQuery = $state('');
  let filterType = $state('all');
  let sortBy = $state('newest');

  onMount(async () => {
    await loadInsights();
  });

  async function loadInsights() {
    loading = true;
    try {
      const response = await api.getInsightsHistory({ limit: 100 });
      insights = response.insights || [];
      filteredInsights = insights;
      applyFilters();
    } catch (error) {
      console.error('Failed to load insights:', error);
      insights = [];
      filteredInsights = [];
    } finally {
      loading = false;
    }
  }

  async function generateNew() {
    generating = true;
    try {
      await fetchPoolInsights();
      await loadInsights();
    } catch (error) {
      console.error('Failed to generate insights:', error);
    } finally {
      generating = false;
    }
  }

  function applyFilters() {
    let filtered = [...insights];

    // Search filter - full text search across all content
    if (searchQuery.trim()) {
      const query = searchQuery.toLowerCase().trim();
      filtered = filtered.filter(i => {
        const searchableText = [
          i.content,
          i.insight_type,
          i.pool_health,
          i.id,
          formatDate(i.timestamp)
        ].join(' ').toLowerCase();

        return searchableText.includes(query);
      });
    }

    // Filter by type
    if (filterType !== 'all') {
      filtered = filtered.filter(i => i.insight_type === filterType);
    }

    // Sort
    if (sortBy === 'newest') {
      filtered.sort((a, b) => new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime());
    } else if (sortBy === 'oldest') {
      filtered.sort((a, b) => new Date(a.timestamp).getTime() - new Date(b.timestamp).getTime());
    } else if (sortBy === 'health') {
      filtered.sort((a, b) => a.pool_health.localeCompare(b.pool_health));
    }

    filteredInsights = filtered;
  }

  // Re-apply filters whenever search, filter, or sort changes
  $effect(() => {
    // Watch these reactive variables
    const _search = searchQuery;
    const _filter = filterType;
    const _sort = sortBy;
    const _insights = insights;

    // Apply filters when any change
    applyFilters();
  });

  function formatDate(timestamp: string): string {
    return new Date(timestamp).toLocaleString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
      hour: 'numeric',
      minute: '2-digit'
    });
  }

  function getTypeColor(type: string): string {
    const colors: Record<string, string> = {
      health: 'var(--glow-teal)',
      patterns: 'var(--glow-cyan)',
      actions: 'var(--glow-amber)',
      distress: 'var(--glow-coral)'
    };
    return colors[type] || 'var(--text-muted)';
  }

  function getHealthColor(health: string): string {
    const colors: Record<string, string> = {
      thriving: 'var(--glow-teal)',
      stressed: 'var(--glow-amber)',
      traumatized: 'var(--glow-coral)',
      dissociated: 'var(--text-ghost)'
    };
    return colors[health] || 'var(--text-muted)';
  }
</script>

<div class="insights-page">
  <header class="page-header">
    <div>
      <h1>Insights</h1>
      <p class="muted">Generated analysis and recommendations</p>
    </div>
    <button
      class="btn-generate"
      onclick={generateNew}
      disabled={generating}
    >
      {generating ? 'Generating...' : 'Generate New'}
    </button>
  </header>

  <!-- Controls -->
  <div class="controls">
    <input
      type="text"
      class="search-input"
      placeholder="Search insights..."
      bind:value={searchQuery}
    />

    <select class="filter-select" bind:value={filterType}>
      <option value="all">All Types</option>
      <option value="health">Health</option>
      <option value="patterns">Patterns</option>
      <option value="actions">Actions</option>
      <option value="distress">Distress</option>
    </select>

    <select class="filter-select" bind:value={sortBy}>
      <option value="newest">Newest First</option>
      <option value="oldest">Oldest First</option>
      <option value="health">By Health</option>
    </select>
  </div>

  <!-- Insights List -->
  {#if loading}
    <div class="loading-state">
      <div class="spinner"></div>
      <p class="muted">Loading insights...</p>
    </div>
  {:else if filteredInsights.length === 0}
    <div class="empty-state">
      <p class="empty-text">No insights found.</p>
      <button class="btn-generate" onclick={generateNew}>
        Generate Your First Insight
      </button>
    </div>
  {:else}
    <div class="insights-grid">
      {#each filteredInsights as insight}
        <article class="insight-card" style="border-left-color: {getTypeColor(insight.insight_type)}">
          <header class="insight-header">
            <div class="insight-meta">
              <span
                class="insight-type mono"
                style="color: {getTypeColor(insight.insight_type)}"
              >
                {insight.insight_type}
              </span>
              <span class="insight-separator">·</span>
              <span
                class="insight-health mono"
                style="color: {getHealthColor(insight.pool_health)}"
              >
                {insight.pool_health}
              </span>
            </div>
            <time class="insight-date mono">{formatDate(insight.timestamp)}</time>
          </header>

          <div class="insight-content">
            {insight.content}
          </div>

          <footer class="insight-footer">
            <div class="insight-stats mono">
              <span>{insight.matter_count} memories</span>
              <span>·</span>
              <span>{insight.synthesis_count} syntheses</span>
              <span>·</span>
              <span>T:{insight.avg_toxicity.toFixed(1)}</span>
              <span>·</span>
              <span>N:{insight.avg_nutrient.toFixed(1)}</span>
            </div>
          </footer>
        </article>
      {/each}
    </div>
  {/if}
</div>

<style>
  .insights-page {
    max-width: 1200px;
    margin: 0 auto;
  }

  .page-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: var(--space-8);
  }

  .page-header h1 {
    margin-bottom: var(--space-2);
  }

  .btn-generate {
    background: var(--surface-2);
    color: var(--glow-cyan);
    border: 1px solid var(--glow-cyan);
    padding: var(--space-3) var(--space-6);
    border-radius: 4px;
    font-size: var(--text-xs);
    font-weight: 500;
    font-family: var(--font-mono);
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
    cursor: pointer;
    transition: all var(--duration-normal) var(--ease-water);
  }

  .btn-generate:hover:not(:disabled) {
    background: rgba(92, 207, 230, 0.1);
    border-color: var(--glow-teal);
    color: var(--glow-teal);
    transform: translateY(-1px);
    box-shadow: 0 0 12px rgba(92, 207, 230, 0.2);
  }

  .btn-generate:disabled {
    opacity: 0.3;
    cursor: not-allowed;
    border-color: var(--border-subtle);
    color: var(--text-ghost);
  }

  /* Controls */
  .controls {
    display: flex;
    gap: var(--space-3);
    margin-bottom: var(--space-6);
    flex-wrap: wrap;
  }

  @media (max-width: 768px) {
    .controls {
      flex-direction: column;
    }

    .search-input {
      width: 100%;
    }

    .filter-select {
      width: 100%;
    }
  }

  .search-input {
    flex: 1;
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-radius: 4px;
    padding: var(--space-3) var(--space-4);
    font-size: var(--text-sm);
    color: var(--text-primary);
    font-family: var(--font-sans);
    transition: all var(--duration-normal) var(--ease-water);
  }

  .search-input::placeholder {
    color: var(--text-ghost);
  }

  .search-input:focus {
    outline: none;
    border-color: var(--glow-cyan);
    background: var(--void-3);
    box-shadow: 0 0 0 1px rgba(92, 207, 230, 0.1);
  }

  .filter-select {
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-radius: 4px;
    padding: var(--space-3) var(--space-4);
    padding-right: var(--space-8);
    font-size: var(--text-xs);
    color: var(--text-secondary);
    font-family: var(--font-mono);
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
    cursor: pointer;
    transition: all var(--duration-normal) var(--ease-water);
    appearance: none;
    background-image: url("data:image/svg+xml,%3Csvg width='12' height='8' viewBox='0 0 12 8' fill='none' xmlns='http://www.w3.org/2000/svg'%3E%3Cpath d='M1 1L6 6L11 1' stroke='%23a09a8c' stroke-width='2' stroke-linecap='round'/%3E%3C/svg%3E");
    background-repeat: no-repeat;
    background-position: right var(--space-3) center;
  }

  .filter-select:hover {
    background: var(--void-3);
    border-color: var(--border-visible);
  }

  .filter-select:focus {
    outline: none;
    border-color: var(--glow-cyan);
    background: var(--void-3);
    box-shadow: 0 0 0 1px rgba(92, 207, 230, 0.1);
  }

  /* States */
  .loading-state,
  .empty-state {
    padding: var(--space-12);
    text-align: center;
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-radius: 4px;
  }

  .spinner {
    width: 20px;
    height: 20px;
    border: 2px solid var(--border-subtle);
    border-top-color: var(--glow-cyan);
    border-radius: 50%;
    margin: 0 auto var(--space-3);
    animation: spin 1.2s linear infinite;
  }

  @keyframes spin {
    to { transform: rotate(360deg); }
  }

  .empty-text {
    color: var(--text-muted);
    margin-bottom: var(--space-4);
  }

  /* Insights Grid */
  .insights-grid {
    display: grid;
    grid-template-columns: 1fr;
    gap: var(--space-4);
  }

  .insight-card {
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-left-width: 3px;
    border-radius: 4px;
    padding: var(--space-6);
    transition: all var(--duration-normal) var(--ease-water);
  }

  .insight-card:hover {
    background: var(--void-3);
    border-color: var(--border-visible);
    transform: translateY(-2px);
  }

  .insight-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: var(--space-4);
    padding-bottom: var(--space-3);
    border-bottom: 1px solid var(--border-subtle);
  }

  .insight-meta {
    display: flex;
    align-items: center;
    gap: var(--space-2);
  }

  .insight-type {
    font-size: var(--text-xs);
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
  }

  .insight-separator {
    color: var(--text-ghost);
  }

  .insight-health {
    font-size: var(--text-xs);
    text-transform: lowercase;
  }

  .insight-date {
    font-size: var(--text-xs);
    color: var(--text-muted);
  }

  .insight-content {
    font-size: var(--text-sm);
    line-height: var(--leading-relaxed);
    color: var(--text-secondary);
    white-space: pre-wrap;
    margin-bottom: var(--space-4);
  }

  .insight-footer {
    padding-top: var(--space-3);
    border-top: 1px solid var(--border-subtle);
  }

  .insight-stats {
    display: flex;
    gap: var(--space-2);
    font-size: var(--text-xs);
    color: var(--text-ghost);
  }
</style>
