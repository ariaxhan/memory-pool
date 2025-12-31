<script lang="ts">
  import { onMount } from 'svelte';
  import HealthOrb from '$lib/components/pool/HealthOrb.svelte';
  import DistressSignals from '$lib/components/pool/DistressSignals.svelte';
  import RecentActivity from '$lib/components/pool/RecentActivity.svelte';
  import PoolStats from '$lib/components/pool/PoolStats.svelte';
  import PoolInsights from '$lib/components/pool/PoolInsights.svelte';
  import { poolState, poolStats, poolInsights, insightsLoading, fetchPoolState, fetchPoolStats, fetchPoolInsights } from '$lib/stores/pool';
  import { fetchMatter, matter } from '$lib/stores/matter';

  onMount(() => {
    fetchPoolState();
    fetchPoolStats();
    fetchMatter({ limit: 5 });
  });

  function handleGenerateInsights() {
    fetchPoolInsights();
  }
</script>

<div class="observe-page animate-fade-in">
  <header class="page-header">
    <h1>Observe</h1>
    <p class="muted">Pool state and health monitoring</p>
  </header>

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

  <!-- LLM Insights Section -->
  <section class="insights-section surface p-6">
    <div class="insights-header">
      <h3 class="section-title">Pool Insights</h3>
      <button
        class="btn btn-secondary"
        onclick={handleGenerateInsights}
        disabled={$insightsLoading}
      >
        {$insightsLoading ? 'Generating...' : $poolInsights ? 'Refresh Insights' : 'Generate Insights'}
      </button>
    </div>
    <PoolInsights insights={$poolInsights} loading={$insightsLoading} />
  </section>
</div>

<style>
  .observe-page {
    max-width: 1400px;
    margin: 0 auto;
  }
  
  .btn {
    background: var(--glow-cyan);
    color: var(--void-0);
    border: none;
    padding: var(--space-2) var(--space-4);
    border-radius: var(--radius-md);
    font-size: var(--text-sm);
    font-weight: 500;
    cursor: pointer;
    transition: all var(--duration-normal) var(--ease-water);
  }

  .page-header {
    margin-bottom: var(--space-8);
  }

  .page-header h1 {
    margin-bottom: var(--space-2);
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

  .insights-section {
    margin-top: var(--space-6);
  }

  .insights-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: var(--space-4);
  }

  .insights-header .section-title {
    margin-bottom: 0;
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
