<script lang="ts">
  import { onMount } from 'svelte';
  import { page } from '$app/stores';
  import { goto } from '$app/navigation';
  import { api } from '$lib/api/client';
  import PreflightPanel from '$lib/components/sparks/PreflightPanel.svelte';
  import { formatRelativeDate } from '$lib/utils/format';

  let spark = $state<any>(null);
  let preflights = $state<any[]>([]);
  let loading = $state(true);
  let error = $state<string | null>(null);
  let rating = $state<number | null>(null);

  const sparkId = $derived($page.params.id);

  const statusColors: Record<string, string> = {
    raw: 'var(--text-muted)',
    challenged: 'var(--glow-amber)',
    validated: 'var(--glow-teal)',
    killed: 'var(--glow-coral)',
    building: 'var(--glow-cyan)',
    shipped: 'var(--glow-purple)'
  };

  async function loadSparkDetails() {
    if (!sparkId) return;

    try {
      loading = true;
      error = null;

      // Load spark and preflights in parallel
      const [sparkData, preflightData] = await Promise.all([
        api.getSparkById(sparkId),
        api.getPreflights(sparkId)
      ]);

      spark = sparkData;
      preflights = preflightData;

      // Track view
      api.trackEngagement({
        entity_type: 'spark',
        entity_id: sparkId,
        action: 'view'
      }).catch(err => console.error('Failed to track engagement:', err));
    } catch (err) {
      error = err instanceof Error ? err.message : 'Failed to load spark details';
      console.error('Error loading spark details:', err);
    } finally {
      loading = false;
    }
  }

  function handleRating(value: number) {
    if (!sparkId) return;

    rating = value;

    api.trackEngagement({
      entity_type: 'spark',
      entity_id: sparkId,
      action: 'rate',
      rating: value
    }).catch(err => console.error('Failed to track rating:', err));
  }

  onMount(() => {
    loadSparkDetails();
  });
</script>

<div class="spark-detail animate-fade-in">
  {#if loading}
    <div class="loading-state">
      <div class="spinner"></div>
      <p>Loading spark details...</p>
    </div>
  {:else if error}
    <div class="error-state">
      <p>Error: {error}</p>
      <button onclick={loadSparkDetails} type="button">Retry</button>
      <button onclick={() => goto('/sparks')} type="button">Back to Sparks</button>
    </div>
  {:else if spark}
    <header class="detail-header">
      <button class="back-button" onclick={() => goto('/sparks')} type="button">
        ← Back to Sparks
      </button>

      <div class="header-content">
        <div class="header-top">
          <span class="spark-id mono">{spark.id}</span>
          <span
            class="status-badge"
            style="--status-color: {statusColors[spark.status] || statusColors.raw}"
          >
            {spark.status}
          </span>
          <span class="spark-date mono muted">{formatRelativeDate(spark.created_at)}</span>
        </div>

        <h1>{spark.title || 'Untitled Spark'}</h1>

        {#if spark.domain || spark.author}
          <div class="metadata">
            {#if spark.domain}
              <span class="domain-tag">{spark.domain}</span>
            {/if}
            {#if spark.author}
              <span class="author mono">by {spark.author}</span>
            {/if}
          </div>
        {/if}
      </div>
    </header>

    <div class="content-section">
      <h2>Content</h2>
      <div class="spark-content">
        {spark.content}
      </div>
    </div>

    {#if preflights.length > 0}
      <div class="preflights-section">
        <h2>Pre-flight Challenges</h2>
        {#each preflights as preflight (preflight.id)}
          <PreflightPanel {preflight} />
        {/each}
      </div>
    {:else}
      <div class="no-preflights">
        <p>No pre-flight challenges yet</p>
      </div>
    {/if}

    <div class="actions-section">
      <div class="rating-group">
        <span class="rating-label">Rate this spark:</span>
        <div class="rating-buttons">
          <button
            class="rating-button"
            class:active={rating === 1}
            onclick={() => handleRating(1)}
            type="button"
          >
            👍 Useful
          </button>
          <button
            class="rating-button"
            class:active={rating === 0}
            onclick={() => handleRating(0)}
            type="button"
          >
            👎 Noise
          </button>
        </div>
      </div>
    </div>
  {/if}
</div>

<style>
  .spark-detail {
    max-width: 900px;
    margin: 0 auto;
    padding: var(--space-6);
  }

  .loading-state,
  .error-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    min-height: 400px;
    gap: var(--space-4);
  }

  .loading-state p,
  .error-state p {
    color: var(--text-muted);
    font-size: var(--text-sm);
  }

  .spinner {
    width: 40px;
    height: 40px;
    border: 3px solid var(--border-subtle);
    border-top-color: var(--glow-cyan);
    border-radius: 50%;
    animation: spin 1s linear infinite;
  }

  @keyframes spin {
    to { transform: rotate(360deg); }
  }

  .error-state button {
    padding: var(--space-2) var(--space-4);
    background: var(--surface-1);
    border: 1px solid var(--border-visible);
    border-radius: var(--radius-md);
    color: var(--text-primary);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .error-state button:hover {
    background: var(--surface-2);
    border-color: var(--glow-cyan);
  }

  .detail-header {
    margin-bottom: var(--space-8);
  }

  .back-button {
    padding: var(--space-2) var(--space-3);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-secondary);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
    font-size: var(--text-sm);
    margin-bottom: var(--space-4);
  }

  .back-button:hover {
    background: var(--surface-2);
    border-color: var(--border-visible);
    color: var(--text-primary);
  }

  .header-content {
    padding: var(--space-5);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
  }

  .header-top {
    display: flex;
    align-items: center;
    gap: var(--space-3);
    margin-bottom: var(--space-3);
  }

  .spark-id {
    font-size: var(--text-xs);
    color: var(--glow-cyan);
  }

  .status-badge {
    font-size: 10px;
    padding: 3px 8px;
    background: color-mix(in srgb, var(--status-color) 15%, transparent);
    border: 1px solid color-mix(in srgb, var(--status-color) 30%, transparent);
    border-radius: var(--radius-sm);
    color: var(--status-color);
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }

  .spark-date {
    font-size: var(--text-xs);
    margin-left: auto;
  }

  h1 {
    font-size: var(--text-2xl);
    font-weight: 500;
    color: var(--text-primary);
    margin: 0 0 var(--space-3) 0;
  }

  .metadata {
    display: flex;
    gap: var(--space-3);
    align-items: center;
  }

  .domain-tag {
    font-size: 10px;
    padding: 2px 6px;
    background: var(--surface-2);
    border-radius: var(--radius-sm);
    color: var(--text-muted);
    text-transform: capitalize;
  }

  .author {
    font-size: var(--text-xs);
    color: var(--text-ghost);
  }

  .content-section,
  .preflights-section {
    margin-bottom: var(--space-8);
  }

  h2 {
    font-size: var(--text-lg);
    font-weight: 500;
    color: var(--text-primary);
    margin: 0 0 var(--space-4) 0;
  }

  .spark-content {
    padding: var(--space-5);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    font-size: var(--text-base);
    color: var(--text-primary);
    line-height: var(--leading-relaxed);
    white-space: pre-wrap;
  }

  .no-preflights {
    padding: var(--space-6);
    text-align: center;
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
  }

  .no-preflights p {
    color: var(--text-muted);
    font-size: var(--text-sm);
  }

  .actions-section {
    padding: var(--space-5);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
  }

  .rating-group {
    display: flex;
    align-items: center;
    gap: var(--space-4);
  }

  .rating-label {
    font-size: var(--text-sm);
    color: var(--text-secondary);
  }

  .rating-buttons {
    display: flex;
    gap: var(--space-2);
  }

  .rating-button {
    padding: var(--space-2) var(--space-4);
    background: var(--surface-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-secondary);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
    font-size: var(--text-sm);
  }

  .rating-button:hover {
    background: var(--surface-3);
    border-color: var(--border-visible);
    color: var(--text-primary);
  }

  .rating-button.active {
    background: var(--glow-cyan);
    border-color: var(--glow-cyan);
    color: var(--void-0);
  }
</style>
