<script lang="ts">
  import { onMount } from 'svelte';
  import {
    activeMode,
    oracleStats,
    oracleStatsLoading,
    oracleAvailable,
    fetchOracleStats,
    checkOracleStatus,
    setActiveMode,
    ORACLE_MODES,
    type OracleMode
  } from '$lib/stores/oracle';

  // Mode components
  import TemporalAnomalyHunter from '$lib/components/oracle/TemporalAnomalyHunter.svelte';
  import PatternInterrogator from '$lib/components/oracle/PatternInterrogator.svelte';
  import EntityTrajectoryMapper from '$lib/components/oracle/EntityTrajectoryMapper.svelte';
  import CompressionPointArchaeology from '$lib/components/oracle/CompressionPointArchaeology.svelte';
  import NutrientExtractionMaximizer from '$lib/components/oracle/NutrientExtractionMaximizer.svelte';
  import SynthesisReactor from '$lib/components/oracle/SynthesisReactor.svelte';
  import BehavioralOracle from '$lib/components/oracle/BehavioralOracle.svelte';

  let initializing = $state(true);

  onMount(async () => {
    await Promise.all([checkOracleStatus(), fetchOracleStats()]);
    initializing = false;
  });

  function handleModeChange(mode: OracleMode) {
    setActiveMode(mode);
  }

  // Stats summary
  let statsSummary = $derived(() => {
    if (!$oracleStats) return null;
    return {
      patterns: $oracleStats.patterns.length,
      people: $oracleStats.people.length,
      gaps: $oracleStats.temporal_gaps.length,
      clusters: $oracleStats.high_toxicity_clusters.length,
      compressed: $oracleStats.nutrient_compressed.length
    };
  });
</script>

<div class="oracle-page">
  <header class="page-header">
    <div>
      <h1>Oracle</h1>
      <p class="muted">Deep analysis and pattern interrogation</p>
    </div>
    <div class="header-status">
      {#if $oracleAvailable}
        <span class="status-badge available">LLM Online</span>
      {:else}
        <span class="status-badge offline">LLM Offline</span>
      {/if}
    </div>
  </header>

  {#if initializing || $oracleStatsLoading}
    <div class="loading-state">
      <div class="spinner"></div>
      <p class="muted">Initializing oracle...</p>
    </div>
  {:else}
    <!-- Stats Overview -->
    {#if statsSummary()}
      <section class="stats-bar">
        <div class="stat-chip">
          <span class="stat-label mono">Patterns</span>
          <span class="stat-value mono">{statsSummary()?.patterns}</span>
        </div>
        <div class="stat-chip">
          <span class="stat-label mono">People</span>
          <span class="stat-value mono">{statsSummary()?.people}</span>
        </div>
        <div class="stat-chip">
          <span class="stat-label mono">Gaps</span>
          <span class="stat-value mono">{statsSummary()?.gaps}</span>
        </div>
        <div class="stat-chip">
          <span class="stat-label mono">Clusters</span>
          <span class="stat-value mono">{statsSummary()?.clusters}</span>
        </div>
        <div class="stat-chip">
          <span class="stat-label mono">Insights</span>
          <span class="stat-value mono">{statsSummary()?.compressed}</span>
        </div>
      </section>
    {/if}

    <!-- Mode Tabs -->
    <nav class="mode-tabs">
      {#each ORACLE_MODES as mode}
        <button
          class="mode-tab"
          class:active={$activeMode === mode.id}
          style="--mode-color: {mode.color}"
          onclick={() => handleModeChange(mode.id)}
        >
          <span class="mode-icon mono">{mode.icon}</span>
          <div class="mode-text">
            <span class="mode-label">{mode.label}</span>
            <span class="mode-desc">{mode.description}</span>
          </div>
        </button>
      {/each}
    </nav>

    <!-- Mode Content -->
    <section class="mode-content">
      {#if $activeMode === 'temporal'}
        <TemporalAnomalyHunter />
      {:else if $activeMode === 'pattern'}
        <PatternInterrogator />
      {:else if $activeMode === 'entity'}
        <EntityTrajectoryMapper />
      {:else if $activeMode === 'compression'}
        <CompressionPointArchaeology />
      {:else if $activeMode === 'nutrient'}
        <NutrientExtractionMaximizer />
      {:else if $activeMode === 'synthesis'}
        <SynthesisReactor />
      {:else if $activeMode === 'behavioral'}
        <BehavioralOracle />
      {/if}
    </section>
  {/if}
</div>

<style>
  .oracle-page {
    max-width: 1400px;
    margin: 0 auto;
  }

  /* Header */
  .page-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: var(--space-6);
  }

  .page-header h1 {
    margin-bottom: var(--space-2);
  }

  .header-status {
    display: flex;
    align-items: center;
  }

  .status-badge {
    padding: var(--space-2) var(--space-4);
    border-radius: var(--radius-sm);
    font-size: var(--text-xs);
    font-family: var(--font-mono);
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
  }

  .status-badge.available {
    background: rgba(65, 181, 160, 0.1);
    border: 1px solid var(--glow-teal);
    color: var(--glow-teal);
  }

  .status-badge.offline {
    background: rgba(232, 90, 90, 0.1);
    border: 1px solid var(--glow-coral);
    color: var(--glow-coral);
  }

  /* Loading State */
  .loading-state {
    padding: var(--space-12);
    text-align: center;
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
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

  /* Stats Bar */
  .stats-bar {
    display: flex;
    gap: var(--space-3);
    flex-wrap: wrap;
    margin-bottom: var(--space-6);
  }

  .stat-chip {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    padding: var(--space-2) var(--space-4);
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
  }

  .stat-label {
    font-size: var(--text-xs);
    color: var(--text-muted);
    text-transform: uppercase;
  }

  .stat-value {
    font-size: var(--text-sm);
    color: var(--text-primary);
    font-weight: 500;
  }

  /* Mode Tabs */
  .mode-tabs {
    display: flex;
    gap: var(--space-2);
    flex-wrap: wrap;
    margin-bottom: var(--space-6);
    padding-bottom: var(--space-4);
    border-bottom: 1px solid var(--border-subtle);
  }

  .mode-tab {
    display: flex;
    align-items: center;
    gap: var(--space-3);
    padding: var(--space-3) var(--space-4);
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    cursor: pointer;
    text-align: left;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .mode-tab:hover {
    background: var(--void-3);
    border-color: var(--border-visible);
  }

  .mode-tab.active {
    background: var(--void-3);
    border-color: var(--mode-color);
    box-shadow: 0 0 12px rgba(0, 0, 0, 0.3), inset 0 0 0 1px var(--mode-color);
  }

  .mode-tab.active .mode-icon {
    color: var(--mode-color);
    text-shadow: 0 0 8px var(--mode-color);
  }

  .mode-icon {
    font-size: var(--text-sm);
    font-weight: 600;
    color: var(--text-muted);
    width: 32px;
    height: 32px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--void-1);
    border-radius: var(--radius-sm);
  }

  .mode-text {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .mode-label {
    font-size: var(--text-sm);
    font-weight: 500;
    color: var(--text-primary);
  }

  .mode-desc {
    font-size: var(--text-xs);
    color: var(--text-muted);
  }

  .mode-tab.active .mode-label {
    color: var(--mode-color);
  }

  /* Mode Content */
  .mode-content {
    min-height: 400px;
  }

  /* Responsive */
  @media (max-width: 1024px) {
    .mode-tabs {
      gap: var(--space-1);
    }

    .mode-tab {
      flex: 1;
      min-width: 140px;
      padding: var(--space-2) var(--space-3);
    }

    .mode-desc {
      display: none;
    }
  }

  @media (max-width: 640px) {
    .mode-tab {
      min-width: 100%;
    }

    .stats-bar {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
    }
  }
</style>
