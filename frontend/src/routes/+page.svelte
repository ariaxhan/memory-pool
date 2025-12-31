<script lang="ts">
  import { onMount } from 'svelte';
  import HealthOrb from '$lib/components/pool/HealthOrb.svelte';
  import DistressSignals from '$lib/components/pool/DistressSignals.svelte';
  import RecentActivity from '$lib/components/pool/RecentActivity.svelte';
  import PoolStats from '$lib/components/pool/PoolStats.svelte';
  import { poolState, poolStats, fetchPoolState, fetchPoolStats, createPoolSnapshot, poolLoading } from '$lib/stores/pool';
  import { fetchMatter, matter } from '$lib/stores/matter';

  let snapshotSuccess = false;

  async function handleCreateSnapshot() {
    try {
      await createPoolSnapshot();
      snapshotSuccess = true;
      setTimeout(() => {
        snapshotSuccess = false;
      }, 3000);
    } catch (err) {
      console.error('Failed to create snapshot:', err);
    }
  }

  onMount(() => {
    fetchPoolState();
    fetchPoolStats();
    fetchMatter({ limit: 5 });
  });
</script>

<div class="observe-page animate-fade-in">
  <header class="page-header">
    <div>
      <h1>Observe</h1>
      <p class="muted">Pool state and health monitoring</p>
    </div>
    <div class="header-actions">
      <button 
        class="btn btn-primary" 
        on:click={handleCreateSnapshot}
        disabled={$poolLoading}
        title="Create a new pool state snapshot"
      >
        {$poolLoading ? 'Creating...' : '🔍 Create Snapshot'}
      </button>
      <a href="/pool-states" class="btn btn-secondary">
        📊 View History
      </a>
    </div>
  </header>

  {#if snapshotSuccess}
    <div class="alert alert-success">
      ✓ Pool state snapshot created successfully
    </div>
  {/if}

  <div class="observe-grid">
    <!-- Health Orb - Main visual indicator -->
    <section class="health-section surface p-6">
      <HealthOrb state={$poolState} />
    </section>

    <!-- Pool Stats -->
    <section class="stats-section surface p-6">
      <h3 class="section-title">Pool Statistics</h3>
      <PoolStats stats={$poolStats} />
    </section>

    <!-- Distress Signals -->
    <section class="distress-section surface p-6">
      <h3 class="section-title">Distress Signals</h3>
      <DistressSignals state={$poolState} />
    </section>

    <!-- Recent Activity -->
    <section class="activity-section surface p-6">
      <h3 class="section-title">Recent Matter</h3>
      <RecentActivity items={$matter.slice(0, 5)} />
    </section>
  </div>
</div>

<style>
  .observe-page {
    max-width: 1400px;
    margin: 0 auto;
  }

  .page-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: var(--space-8);
    flex-wrap: wrap;
    gap: var(--space-4);
  }

  .page-header h1 {
    margin-bottom: var(--space-2);
  }

  .header-actions {
    display: flex;
    gap: var(--space-3);
  }
  
  .btn {
    padding: var(--space-2) var(--space-4);
    border-radius: var(--radius-md);
    font-size: var(--text-sm);
    font-weight: 500;
    cursor: pointer;
    transition: all var(--duration-normal) var(--ease-water);
    border: none;
    text-decoration: none;
    display: inline-flex;
    align-items: center;
    justify-content: center;
  }

  .btn-primary {
    background: var(--glow-cyan);
    color: var(--void-0);
  }

  .btn-primary:hover:not(:disabled) {
    background: var(--glow-cyan-bright);
    box-shadow: 0 0 20px rgba(0, 255, 200, 0.3);
  }

  .btn-secondary {
    background: var(--surface-2);
    color: var(--text-primary);
    border: 1px solid var(--border-color);
  }

  .btn-secondary:hover {
    background: var(--surface-3);
  }

  .btn:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  .alert {
    padding: var(--space-4);
    border-radius: var(--radius-md);
    margin-bottom: var(--space-4);
  }

  .alert-success {
    background: rgba(0, 255, 200, 0.1);
    border: 1px solid var(--glow-cyan);
    color: var(--glow-cyan);
  }

  .observe-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    grid-template-rows: auto auto;
    gap: var(--space-6);
  }

  .health-section {
    grid-column: 1;
    grid-row: 1 / 3;
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 400px;
  }

  .stats-section {
    grid-column: 2;
    grid-row: 1;
  }

  .distress-section {
    grid-column: 2;
    grid-row: 2;
  }

  .activity-section {
    grid-column: 1 / 3;
    grid-row: 3;
  }

  .section-title {
    font-size: var(--text-sm);
    font-weight: 500;
    letter-spacing: var(--tracking-wide);
    text-transform: uppercase;
    color: var(--text-secondary);
    margin-bottom: var(--space-4);
  }

  @media (max-width: 900px) {
    .observe-grid {
      grid-template-columns: 1fr;
    }

    .health-section,
    .stats-section,
    .distress-section,
    .activity-section {
      grid-column: 1;
      grid-row: auto;
    }
  }
</style>
