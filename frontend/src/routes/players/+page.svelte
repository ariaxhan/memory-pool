<script lang="ts">
  import { onMount } from 'svelte';
  import { api } from '$lib/api/client';
  import PlayerCard from '$lib/components/players/PlayerCard.svelte';

  let players = $state<any[]>([]);
  let loading = $state(true);
  let error = $state<string | null>(null);
  let filter = $state<string>('all');

  // Group players by domain
  const playersByDomain = $derived.by(() => {
    if (filter === 'all') {
      // Group by domain
      const grouped = players.reduce((acc, player) => {
        const domain = player.domain || 'Other';
        if (!acc[domain]) {
          acc[domain] = [];
        }
        acc[domain].push(player);
        return acc;
      }, {} as Record<string, any[]>);
      return grouped;
    } else {
      // Filter by domain
      const filtered = players.filter(p => p.domain === filter);
      return { [filter]: filtered };
    }
  });

  const domains = $derived(Array.from(new Set(players.map(p => p.domain || 'Other'))).sort());

  async function loadPlayers() {
    try {
      loading = true;
      error = null;
      const domain = filter === 'all' ? undefined : filter;
      players = await api.getPlayers(domain);
    } catch (err) {
      error = err instanceof Error ? err.message : 'Failed to load players';
      console.error('Error loading players:', err);
    } finally {
      loading = false;
    }
  }

  onMount(() => {
    loadPlayers();
  });

  $effect(() => {
    loadPlayers();
  });
</script>

<div class="players-page animate-fade-in">
  <header class="page-header">
    <div>
      <h1>Players</h1>
      <p class="subtitle">Who's building what</p>
    </div>
  </header>

  <!-- Filter bar -->
  <div class="filter-bar">
    <button
      class="filter-button"
      class:active={filter === 'all'}
      onclick={() => filter = 'all'}
      type="button"
    >
      All Domains
    </button>
    {#each domains as domain}
      <button
        class="filter-button"
        class:active={filter === domain}
        onclick={() => filter = domain}
        type="button"
      >
        {domain}
      </button>
    {/each}
  </div>

  <!-- Content area -->
  <div class="content">
    {#if loading}
      <div class="loading-state">
        <div class="spinner"></div>
        <p>Loading players...</p>
      </div>
    {:else if error}
      <div class="error-state">
        <p>Error: {error}</p>
        <button onclick={loadPlayers} type="button">Retry</button>
      </div>
    {:else if players.length === 0}
      <div class="empty-state">
        <p>No players found</p>
        {#if filter !== 'all'}
          <button onclick={() => filter = 'all'} type="button">Clear filter</button>
        {/if}
      </div>
    {:else}
      <div class="domains-container">
        {#each Object.entries(playersByDomain) as [domain, domainPlayers]}
          <div class="domain-section">
            <h2 class="domain-header">{domain}</h2>
            <div class="players-grid">
              {#each (domainPlayers as any[]) as player (player.id)}
                <PlayerCard {player} />
              {/each}
            </div>
          </div>
        {/each}
      </div>
    {/if}
  </div>
</div>

<style>
  .players-page {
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
    border-color: var(--glow-purple);
    color: var(--glow-purple);
  }

  .content {
    min-height: 400px;
  }

  .domains-container {
    display: flex;
    flex-direction: column;
    gap: var(--space-8);
  }

  .domain-section {
    display: flex;
    flex-direction: column;
    gap: var(--space-4);
  }

  .domain-header {
    font-size: var(--text-lg);
    font-weight: 500;
    color: var(--glow-purple);
    margin: 0;
    padding-bottom: var(--space-2);
    border-bottom: 2px solid var(--border-subtle);
  }

  .players-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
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
    .players-grid {
      grid-template-columns: 1fr;
    }
  }
</style>
