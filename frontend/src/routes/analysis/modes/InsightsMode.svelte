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

  interface Person {
    name: string;
    count: number;
  }

  let insights: Insight[] = $state([]);
  let loading = $state(true);
  let generating = $state(false);
  let searchQuery = $state('');
  let selectedType = $state<string | null>(null);

  // Advanced analysis state
  let people: Person[] = $state([]);
  let selectedPerson = $state('');
  let relationshipAnalysis = $state<any>(null);
  let relationshipLoading = $state(false);

  let selectedMonth = $state(new Date().getMonth() + 1);
  let cyclicalAnalysis = $state<any>(null);
  let cyclicalLoading = $state(false);

  let layerAnalysis = $state<any>(null);
  let layerLoading = $state(false);

  // Computed values
  let latestInsight = $derived(insights[0]);
  let healthInsights = $derived(insights.filter(i => i.insight_type === 'health'));
  let patternInsights = $derived(insights.filter(i => i.insight_type === 'patterns'));
  let actionInsights = $derived(insights.filter(i => i.insight_type === 'actions'));
  let distressInsights = $derived(insights.filter(i => i.insight_type === 'distress'));

  // Stats
  let totalInsights = $derived(insights.length);
  let avgToxicity = $derived(
    insights.length > 0 
      ? insights.reduce((sum, i) => sum + i.avg_toxicity, 0) / insights.length 
      : 0
  );
  let avgNutrient = $derived(
    insights.length > 0 
      ? insights.reduce((sum, i) => sum + i.avg_nutrient, 0) / insights.length 
      : 0
  );
  let healthTrend = $derived(
    insights.length >= 2 
      ? getHealthTrend(insights[0].pool_health, insights[1].pool_health)
      : 'stable'
  );

  // Filtered view
  let displayedInsights = $derived(
    selectedType 
      ? insights.filter(i => i.insight_type === selectedType)
      : insights
  );

  let searchedInsights = $derived(
    searchQuery.trim()
      ? displayedInsights.filter(i => {
          const query = searchQuery.toLowerCase().trim();
          return [i.content, i.insight_type, i.pool_health, formatDate(i.timestamp)]
            .join(' ')
            .toLowerCase()
            .includes(query);
        })
      : displayedInsights
  );

  onMount(async () => {
    await Promise.all([loadInsights(), loadPeople()]);
  });

  async function loadPeople() {
    try {
      const response = await api.listPeople();
      people = response.people || [];
    } catch (error) {
      console.error('Failed to load people:', error);
    }
  }

  async function analyzeRelationship() {
    if (!selectedPerson.trim()) return;
    relationshipLoading = true;
    relationshipAnalysis = null;
    try {
      relationshipAnalysis = await api.analyzeRelationship(selectedPerson);
    } catch (error) {
      console.error('Failed to analyze relationship:', error);
    } finally {
      relationshipLoading = false;
    }
  }

  async function analyzeCycles() {
    cyclicalLoading = true;
    cyclicalAnalysis = null;
    try {
      cyclicalAnalysis = await api.analyzeCycles(selectedMonth);
    } catch (error) {
      console.error('Failed to analyze cycles:', error);
    } finally {
      cyclicalLoading = false;
    }
  }

  async function analyzeLayerBalance() {
    layerLoading = true;
    layerAnalysis = null;
    try {
      layerAnalysis = await api.analyzeLayerBalance();
    } catch (error) {
      console.error('Failed to analyze layers:', error);
    } finally {
      layerLoading = false;
    }
  }

  const monthNames = [
    'January', 'February', 'March', 'April', 'May', 'June',
    'July', 'August', 'September', 'October', 'November', 'December'
  ];

  async function loadInsights() {
    loading = true;
    try {
      const response = await api.getInsightsHistory({ limit: 100 });
      insights = (response.insights || []).sort((a: Insight, b: Insight) => 
        new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime()
      );
    } catch (error) {
      console.error('Failed to load insights:', error);
      insights = [];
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

  function getHealthTrend(current: string, previous: string): string {
    const healthOrder = ['dissociated', 'traumatized', 'stressed', 'thriving'];
    const currentIdx = healthOrder.indexOf(current);
    const previousIdx = healthOrder.indexOf(previous);
    
    if (currentIdx > previousIdx) return 'improving';
    if (currentIdx < previousIdx) return 'declining';
    return 'stable';
  }

  function formatDate(timestamp: string): string {
    return new Date(timestamp).toLocaleString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
      hour: 'numeric',
      minute: '2-digit'
    });
  }

  function formatDateShort(timestamp: string): string {
    return new Date(timestamp).toLocaleString('en-US', {
      month: 'short',
      day: 'numeric'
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

  function getTrendIcon(trend: string): string {
    if (trend === 'improving') return '↗';
    if (trend === 'declining') return '↘';
    return '→';
  }

  function getTrendColor(trend: string): string {
    if (trend === 'improving') return 'var(--glow-teal)';
    if (trend === 'declining') return 'var(--glow-coral)';
    return 'var(--text-muted)';
  }
</script>

<div class="insights-page">
  <header class="page-header">
    <div>
      <h1>Insights</h1>
      <p class="muted">AI-generated analysis and recommendations</p>
    </div>
    <button
      class="btn-generate"
      onclick={generateNew}
      disabled={generating}
    >
      {generating ? 'Generating...' : 'Generate New'}
    </button>
  </header>

  {#if loading}
    <div class="loading-state">
      <div class="spinner"></div>
      <p class="muted">Loading insights...</p>
    </div>
  {:else if insights.length === 0}
    <div class="empty-state">
      <p class="empty-text">No insights generated yet.</p>
      <p class="muted">Generate your first insight to see AI-powered analysis of your memory pool.</p>
      <button class="btn-generate" onclick={generateNew}>
        Generate Your First Insight
      </button>
    </div>
  {:else}
    <!-- Overview Stats -->
    <section class="overview-section">
      <h2 class="section-title">Overview</h2>
      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-label mono">Total Insights</div>
          <div class="stat-value">{totalInsights}</div>
          <div class="stat-breakdown mono">
            <span style="color: {getTypeColor('health')}">{healthInsights.length} health</span>
            <span>·</span>
            <span style="color: {getTypeColor('patterns')}">{patternInsights.length} patterns</span>
            <span>·</span>
            <span style="color: {getTypeColor('actions')}">{actionInsights.length} actions</span>
          </div>
        </div>

        <div class="stat-card">
          <div class="stat-label mono">Current Health</div>
          <div class="stat-value" style="color: {getHealthColor(latestInsight?.pool_health || 'dissociated')}">
            {latestInsight?.pool_health || 'unknown'}
          </div>
          <div class="stat-breakdown mono">
            <span style="color: {getTrendColor(healthTrend)}">
              {getTrendIcon(healthTrend)} {healthTrend}
            </span>
          </div>
        </div>

        <div class="stat-card">
          <div class="stat-label mono">Avg Toxicity</div>
          <div class="stat-value" style="color: {avgToxicity > 3 ? 'var(--glow-coral)' : avgToxicity > 2 ? 'var(--glow-amber)' : 'var(--glow-teal)'}">
            {avgToxicity.toFixed(1)}
          </div>
          <div class="stat-breakdown mono">
            <span class="muted">out of 5.0</span>
          </div>
        </div>

        <div class="stat-card">
          <div class="stat-label mono">Avg Nutrient</div>
          <div class="stat-value" style="color: {avgNutrient > 3 ? 'var(--glow-teal)' : avgNutrient > 2 ? 'var(--glow-amber)' : 'var(--glow-coral)'}">
            {avgNutrient.toFixed(1)}
          </div>
          <div class="stat-breakdown mono">
            <span class="muted">out of 5.0</span>
          </div>
        </div>
      </div>
    </section>

    <!-- Latest Insight Spotlight -->
    {#if latestInsight}
      <section class="spotlight-section">
        <h2 class="section-title">Latest Insight</h2>
        <article class="spotlight-card" style="border-left-color: {getTypeColor(latestInsight.insight_type)}">
          <header class="spotlight-header">
            <div class="spotlight-meta">
              <span class="spotlight-type mono" style="color: {getTypeColor(latestInsight.insight_type)}">
                {latestInsight.insight_type}
              </span>
              <span class="separator">·</span>
              <span class="spotlight-health mono" style="color: {getHealthColor(latestInsight.pool_health)}">
                {latestInsight.pool_health}
              </span>
              <span class="separator">·</span>
              <time class="spotlight-date mono">{formatDate(latestInsight.timestamp)}</time>
            </div>
          </header>
          <div class="spotlight-content">{latestInsight.content}</div>
          <footer class="spotlight-footer mono">
            <span>{latestInsight.matter_count} memories</span>
            <span>·</span>
            <span>{latestInsight.synthesis_count} syntheses</span>
            <span>·</span>
            <span>T:{latestInsight.avg_toxicity.toFixed(1)}</span>
            <span>·</span>
            <span>N:{latestInsight.avg_nutrient.toFixed(1)}</span>
          </footer>
        </article>
      </section>
    {/if}

    <!-- Advanced Analysis Section -->
    <section class="advanced-section">
      <h2 class="section-title">Advanced Analysis</h2>
      <div class="advanced-grid">
        <!-- Relationship Dynamics -->
        <div class="analysis-card">
          <h3 class="analysis-title">Relationship Dynamics</h3>
          <p class="analysis-desc">Analyze patterns with a specific person</p>
          <div class="analysis-controls">
            <div class="input-group">
              <input
                type="text"
                class="analysis-input"
                placeholder="Enter name..."
                bind:value={selectedPerson}
                list="people-list"
              />
              <datalist id="people-list">
                {#each people as person}
                  <option value={person.name}>{person.name} ({person.count} mentions)</option>
                {/each}
              </datalist>
            </div>
            <button
              class="analysis-btn"
              onclick={analyzeRelationship}
              disabled={relationshipLoading || !selectedPerson.trim()}
            >
              {relationshipLoading ? 'Analyzing...' : 'Analyze'}
            </button>
          </div>
          {#if relationshipAnalysis}
            <div class="analysis-result">
              <div class="result-meta mono">
                {relationshipAnalysis.memory_count} memories | T:{relationshipAnalysis.avg_toxicity} N:{relationshipAnalysis.avg_nutrient}
              </div>
              <div class="result-content">{relationshipAnalysis.analysis}</div>
            </div>
          {/if}
        </div>

        <!-- Cyclical Patterns -->
        <div class="analysis-card">
          <h3 class="analysis-title">Cyclical Patterns</h3>
          <p class="analysis-desc">Find recurring themes by month</p>
          <div class="analysis-controls">
            <select class="analysis-select" bind:value={selectedMonth}>
              {#each monthNames as month, i}
                <option value={i + 1}>{month}</option>
              {/each}
            </select>
            <button
              class="analysis-btn"
              onclick={analyzeCycles}
              disabled={cyclicalLoading}
            >
              {cyclicalLoading ? 'Analyzing...' : 'Analyze'}
            </button>
          </div>
          {#if cyclicalAnalysis}
            <div class="analysis-result">
              <div class="result-meta mono">
                {cyclicalAnalysis.memory_count} memories across {cyclicalAnalysis.years_covered?.length || 0} years
              </div>
              <div class="result-content">{cyclicalAnalysis.analysis}</div>
            </div>
          {/if}
        </div>

        <!-- Layer Balance -->
        <div class="analysis-card">
          <h3 class="analysis-title">Layer Balance</h3>
          <p class="analysis-desc">Understand your life domain focus</p>
          <div class="analysis-controls">
            <button
              class="analysis-btn full-width"
              onclick={analyzeLayerBalance}
              disabled={layerLoading}
            >
              {layerLoading ? 'Analyzing...' : 'Analyze Layer Balance'}
            </button>
          </div>
          {#if layerAnalysis}
            <div class="analysis-result">
              <div class="layer-bars">
                {#each Object.entries(layerAnalysis.percentages || {}) as [layer, pct]}
                  <div class="layer-bar-row">
                    <span class="layer-name mono">{layer}</span>
                    <div class="layer-bar-bg">
                      <div class="layer-bar-fill" style="width: {pct}%"></div>
                    </div>
                    <span class="layer-pct mono">{pct}%</span>
                  </div>
                {/each}
              </div>
              <div class="result-content">{layerAnalysis.analysis}</div>
            </div>
          {/if}
        </div>
      </div>
    </section>

    <!-- Categorized Insights -->
    <section class="categories-section">
      <div class="section-header">
        <h2 class="section-title">All Insights</h2>
        <div class="controls">
          <input
            type="text"
            class="search-input"
            placeholder="Search insights..."
            bind:value={searchQuery}
          />
        </div>
      </div>

      <!-- Category Tabs -->
      <div class="category-tabs">
        <button
          class="tab"
          class:active={selectedType === null}
          onclick={() => selectedType = null}
        >
          All ({insights.length})
        </button>
        <button
          class="tab"
          class:active={selectedType === 'health'}
          style="--tab-color: {getTypeColor('health')}"
          onclick={() => selectedType = 'health'}
        >
          Health ({healthInsights.length})
        </button>
        <button
          class="tab"
          class:active={selectedType === 'patterns'}
          style="--tab-color: {getTypeColor('patterns')}"
          onclick={() => selectedType = 'patterns'}
        >
          Patterns ({patternInsights.length})
        </button>
        <button
          class="tab"
          class:active={selectedType === 'actions'}
          style="--tab-color: {getTypeColor('actions')}"
          onclick={() => selectedType = 'actions'}
        >
          Actions ({actionInsights.length})
        </button>
        {#if distressInsights.length > 0}
          <button
            class="tab"
            class:active={selectedType === 'distress'}
            style="--tab-color: {getTypeColor('distress')}"
            onclick={() => selectedType = 'distress'}
          >
            Distress ({distressInsights.length})
          </button>
        {/if}
      </div>

      <!-- Insights List -->
      {#if searchedInsights.length === 0}
        <div class="empty-results">
          <p class="muted">No insights match your search.</p>
        </div>
      {:else}
        <div class="insights-list">
          {#each searchedInsights as insight, i}
            {#if i === 0 || formatDateShort(insight.timestamp) !== formatDateShort(searchedInsights[i-1].timestamp)}
              <div class="date-divider mono">{formatDateShort(insight.timestamp)}</div>
            {/if}
            <article class="insight-card" style="border-left-color: {getTypeColor(insight.insight_type)}">
              <header class="insight-header">
                <div class="insight-meta">
                  <span class="insight-type mono" style="color: {getTypeColor(insight.insight_type)}">
                    {insight.insight_type}
                  </span>
                  <span class="separator">·</span>
                  <span class="insight-health mono" style="color: {getHealthColor(insight.pool_health)}">
                    {insight.pool_health}
                  </span>
                </div>
                <time class="insight-time mono">{new Date(insight.timestamp).toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit' })}</time>
              </header>
              <div class="insight-content">{insight.content}</div>
              <footer class="insight-footer mono">
                <span>{insight.matter_count}m</span>
                <span>·</span>
                <span>{insight.synthesis_count}s</span>
                <span>·</span>
                <span>T:{insight.avg_toxicity.toFixed(1)}</span>
                <span>·</span>
                <span>N:{insight.avg_nutrient.toFixed(1)}</span>
              </footer>
            </article>
          {/each}
        </div>
      {/if}
    </section>
  {/if}
</div>

<style>
  .insights-page {
    max-width: 1400px;
    margin: 0 auto;
  }

  /* Header */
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

  /* States */
  .loading-state,
  .empty-state {
    padding: var(--space-12);
    text-align: center;
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-radius: 4px;
  }

  .empty-state p {
    margin-bottom: var(--space-3);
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

  /* Overview Section */
  .overview-section {
    margin-bottom: var(--space-10);
  }

  .section-title {
    font-size: var(--text-base);
    font-weight: 500;
    color: var(--text-primary);
    margin-bottom: var(--space-4);
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
    font-family: var(--font-mono);
  }

  .stats-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
    gap: var(--space-4);
  }

  .stat-card {
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-radius: 4px;
    padding: var(--space-6);
    transition: all var(--duration-normal) var(--ease-water);
  }

  .stat-card:hover {
    background: var(--void-3);
    border-color: var(--border-visible);
    transform: translateY(-2px);
  }

  .stat-label {
    font-size: var(--text-xs);
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
    margin-bottom: var(--space-2);
  }

  .stat-value {
    font-size: var(--text-3xl);
    font-weight: 600;
    color: var(--text-primary);
    margin-bottom: var(--space-2);
    font-family: var(--font-mono);
  }

  .stat-breakdown {
    font-size: var(--text-xs);
    color: var(--text-ghost);
    display: flex;
    gap: var(--space-2);
    align-items: center;
  }

  /* Spotlight Section */
  .spotlight-section {
    margin-bottom: var(--space-10);
  }

  .spotlight-card {
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-left-width: 4px;
    border-radius: 4px;
    padding: var(--space-8);
    transition: all var(--duration-normal) var(--ease-water);
  }

  .spotlight-card:hover {
    background: var(--void-3);
    border-color: var(--border-visible);
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
  }

  .spotlight-header {
    margin-bottom: var(--space-6);
    padding-bottom: var(--space-4);
    border-bottom: 1px solid var(--border-subtle);
  }

  .spotlight-meta {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    flex-wrap: wrap;
  }

  .spotlight-type {
    font-size: var(--text-sm);
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
  }

  .spotlight-health {
    font-size: var(--text-sm);
    text-transform: lowercase;
  }

  .spotlight-date {
    font-size: var(--text-xs);
    color: var(--text-muted);
  }

  .spotlight-content {
    font-size: var(--text-base);
    line-height: var(--leading-relaxed);
    color: var(--text-secondary);
    white-space: pre-wrap;
    margin-bottom: var(--space-6);
  }

  .spotlight-footer {
    padding-top: var(--space-4);
    border-top: 1px solid var(--border-subtle);
    display: flex;
    gap: var(--space-2);
    font-size: var(--text-xs);
    color: var(--text-ghost);
  }

  /* Categories Section */
  .categories-section {
    margin-bottom: var(--space-10);
  }

  .section-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: var(--space-4);
    gap: var(--space-4);
    flex-wrap: wrap;
  }

  .controls {
    display: flex;
    gap: var(--space-3);
    flex: 1;
    max-width: 400px;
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

  /* Category Tabs */
  .category-tabs {
    display: flex;
    gap: var(--space-2);
    margin-bottom: var(--space-6);
    flex-wrap: wrap;
    border-bottom: 1px solid var(--border-subtle);
    padding-bottom: var(--space-4);
  }

  .tab {
    background: transparent;
    border: 1px solid var(--border-subtle);
    border-radius: 4px;
    padding: var(--space-2) var(--space-4);
    font-size: var(--text-xs);
    font-family: var(--font-mono);
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
    color: var(--text-secondary);
    cursor: pointer;
    transition: all var(--duration-normal) var(--ease-water);
  }

  .tab:hover {
    background: var(--void-3);
    border-color: var(--border-visible);
    color: var(--text-primary);
  }

  .tab.active {
    background: var(--void-3);
    border-color: var(--tab-color, var(--glow-cyan));
    color: var(--tab-color, var(--glow-cyan));
    box-shadow: 0 0 8px rgba(92, 207, 230, 0.15);
  }

  /* Insights List */
  .insights-list {
    display: flex;
    flex-direction: column;
    gap: var(--space-3);
  }

  .date-divider {
    font-size: var(--text-xs);
    color: var(--text-ghost);
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
    margin-top: var(--space-4);
    margin-bottom: var(--space-2);
    padding-left: var(--space-2);
  }

  .insight-card {
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-left-width: 3px;
    border-radius: 4px;
    padding: var(--space-5);
    transition: all var(--duration-normal) var(--ease-water);
  }

  .insight-card:hover {
    background: var(--void-3);
    border-color: var(--border-visible);
    transform: translateX(4px);
  }

  .insight-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: var(--space-3);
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

  .insight-health {
    font-size: var(--text-xs);
    text-transform: lowercase;
  }

  .insight-time {
    font-size: var(--text-xs);
    color: var(--text-muted);
  }

  .insight-content {
    font-size: var(--text-sm);
    line-height: var(--leading-relaxed);
    color: var(--text-secondary);
    white-space: pre-wrap;
    margin-bottom: var(--space-3);
  }

  .insight-footer {
    display: flex;
    gap: var(--space-2);
    font-size: var(--text-xs);
    color: var(--text-ghost);
  }

  .separator {
    color: var(--text-ghost);
  }

  .empty-results {
    padding: var(--space-8);
    text-align: center;
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-radius: 4px;
  }

  /* Advanced Analysis Section */
  .advanced-section {
    margin-bottom: var(--space-10);
  }

  .advanced-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
    gap: var(--space-4);
  }

  .analysis-card {
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-radius: 4px;
    padding: var(--space-6);
    transition: all var(--duration-normal) var(--ease-water);
  }

  .analysis-card:hover {
    border-color: var(--border-visible);
  }

  .analysis-title {
    font-size: var(--text-base);
    font-weight: 500;
    color: var(--text-primary);
    margin: 0 0 var(--space-2) 0;
  }

  .analysis-desc {
    font-size: var(--text-sm);
    color: var(--text-muted);
    margin: 0 0 var(--space-4) 0;
  }

  .analysis-controls {
    display: flex;
    gap: var(--space-3);
    margin-bottom: var(--space-4);
  }

  .input-group {
    flex: 1;
  }

  .analysis-input,
  .analysis-select {
    width: 100%;
    padding: var(--space-2) var(--space-3);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-primary);
    font-size: var(--text-sm);
    transition: all var(--duration-fast) var(--ease-water);
  }

  .analysis-input:focus,
  .analysis-select:focus {
    outline: none;
    border-color: var(--glow-cyan);
  }

  .analysis-input::placeholder {
    color: var(--text-ghost);
  }

  .analysis-select {
    cursor: pointer;
  }

  .analysis-btn {
    padding: var(--space-2) var(--space-4);
    background: var(--surface-2);
    border: 1px solid var(--glow-cyan);
    border-radius: var(--radius-md);
    color: var(--glow-cyan);
    font-size: var(--text-sm);
    font-weight: 500;
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
    white-space: nowrap;
  }

  .analysis-btn:hover:not(:disabled) {
    background: rgba(92, 207, 230, 0.1);
  }

  .analysis-btn:disabled {
    opacity: 0.4;
    cursor: not-allowed;
  }

  .analysis-btn.full-width {
    width: 100%;
  }

  .analysis-result {
    margin-top: var(--space-4);
    padding-top: var(--space-4);
    border-top: 1px solid var(--border-subtle);
  }

  .result-meta {
    font-size: var(--text-xs);
    color: var(--text-muted);
    margin-bottom: var(--space-3);
  }

  .result-content {
    font-size: var(--text-sm);
    line-height: var(--leading-relaxed);
    color: var(--text-secondary);
    white-space: pre-wrap;
  }

  .layer-bars {
    display: flex;
    flex-direction: column;
    gap: var(--space-2);
    margin-bottom: var(--space-4);
  }

  .layer-bar-row {
    display: flex;
    align-items: center;
    gap: var(--space-3);
  }

  .layer-name {
    font-size: var(--text-xs);
    color: var(--text-secondary);
    width: 90px;
    text-transform: capitalize;
  }

  .layer-bar-bg {
    flex: 1;
    height: 8px;
    background: var(--surface-1);
    border-radius: 4px;
    overflow: hidden;
  }

  .layer-bar-fill {
    height: 100%;
    background: var(--glow-cyan);
    border-radius: 4px;
    transition: width var(--duration-normal) var(--ease-water);
  }

  .layer-pct {
    font-size: var(--text-xs);
    color: var(--text-muted);
    width: 40px;
    text-align: right;
  }

  /* Responsive */
  @media (max-width: 768px) {
    .stats-grid {
      grid-template-columns: 1fr;
    }

    .section-header {
      flex-direction: column;
      align-items: flex-start;
    }

    .controls {
      width: 100%;
      max-width: none;
    }

    .category-tabs {
      overflow-x: auto;
      flex-wrap: nowrap;
      padding-bottom: var(--space-2);
    }
  }
</style>
