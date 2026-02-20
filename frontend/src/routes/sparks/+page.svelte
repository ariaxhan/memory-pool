<script lang="ts">
  import { onMount } from 'svelte';
  import { goto } from '$app/navigation';
  import { api } from '$lib/api/client';
  import SparkCard from '$lib/components/sparks/SparkCard.svelte';

  let sparks = $state<any[]>([]);
  let loading = $state(true);
  let error = $state<string | null>(null);
  let filter = $state<string>('all');

  const filterOptions = [
    { value: 'all', label: 'All' },
    { value: 'raw', label: 'Raw' },
    { value: 'challenged', label: 'Challenged' },
    { value: 'validated', label: 'Validated' },
    { value: 'killed', label: 'Killed' },
    { value: 'building', label: 'Building' },
    { value: 'shipped', label: 'Shipped' }
  ];

  async function loadSparks() {
    try {
      loading = true;
      error = null;
      const status = filter === 'all' ? undefined : filter;
      sparks = await api.getSparks(status);
    } catch (err) {
      error = err instanceof Error ? err.message : 'Failed to load sparks';
      console.error('Error loading sparks:', err);
    } finally {
      loading = false;
    }
  }

  function handleSparkClick(sparkId: string) {
    // Track view engagement
    api.trackEngagement({
      entity_type: 'spark',
      entity_id: sparkId,
      action: 'view'
    }).catch(err => console.error('Failed to track engagement:', err));

    goto(`/sparks/${sparkId}`);
  }

  onMount(() => {
    loadSparks();
  });

  $effect(() => {
    loadSparks();
  });
</script>

<div class="sparks-page animate-fade-in">
  <header class="page-header">
    <div>
      <h1>Sparks</h1>
      <p class="subtitle">Ideas, challenges, and momentum</p>
    </div>
  </header>

  <!-- Filter bar -->
  <div class="filter-bar">
    {#each filterOptions as opt}
      <button
        class="filter-button"
        class:active={filter === opt.value}
        onclick={() => filter = opt.value}
        type="button"
      >
        {opt.label}
      </button>
    {/each}
  </div>

  <!-- Content area -->
  <div class="content">
    {#if loading}
      <div class="loading-state">
        <div class="spinner"></div>
        <p>Loading sparks...</p>
      </div>
    {:else if error}
      <div class="error-state">
        <p>Error: {error}</p>
        <button onclick={loadSparks} type="button">Retry</button>
      </div>
    {:else if sparks.length === 0}
      <div class="empty-state">
        <p>No sparks found</p>
        {#if filter !== 'all'}
          <button onclick={() => filter = 'all'} type="button">Clear filter</button>
        {/if}
      </div>
    {:else}
      <div class="sparks-grid">
        {#each sparks as spark (spark.id)}
          <SparkCard
            {spark}
            onClick={() => handleSparkClick(spark.id)}
          />
        {/each}
      </div>
    {/if}
  </div>
</div>

<style>
  .sparks-page {
    max-width: 1200px;
    margin: 0 auto;
    padding: var(--space-6);
  }

  .page-header {
    margin-bottom: var(--space-6);
  }

  .page-header h1 {
    margin: 0;
    font-size: var(--text-2xl);
    font-weight: 500;
    color: var(--text-primary);
  }

  .subtitle {
    margin: var(--space-1) 0 0 0;
    font-size: var(--text-sm);
    color: var(--text-muted);
  }

  .filter-bar {
    display: flex;
    gap: var(--space-2);
    margin-bottom: var(--space-6);
    flex-wrap: wrap;
  }

  .filter-button {
    padding: var(--space-2) var(--space-4);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-secondary);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
    font-size: var(--text-sm);
  }

  .filter-button:hover {
    background: var(--surface-2);
    border-color: var(--border-visible);
  }

  .filter-button.active {
    background: var(--surface-2);
    border-color: var(--glow-cyan);
    color: var(--glow-cyan);
  }

  .content {
    min-height: 400px;
  }

  .sparks-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
    gap: var(--space-4);
  }

  .loading-state,
  .error-state,
  .empty-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    min-height: 300px;
    gap: var(--space-4);
  }

  .loading-state p,
  .error-state p,
  .empty-state p {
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

  .error-state button,
  .empty-state button {
    padding: var(--space-2) var(--space-4);
    background: var(--surface-1);
    border: 1px solid var(--border-visible);
    border-radius: var(--radius-md);
    color: var(--text-primary);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .error-state button:hover,
  .empty-state button:hover {
    background: var(--surface-2);
    border-color: var(--glow-cyan);
  }

  @media (max-width: 768px) {
    .sparks-grid {
      grid-template-columns: 1fr;
    }
  }
</style>
