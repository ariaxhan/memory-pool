<script lang="ts">
  import type { PoolStats } from '$lib/stores/pool';

  let { stats }: { stats: PoolStats } = $props();

  const totalLayers = $derived(
    Object.values(stats.layer_distribution).reduce((a, b) => a + b, 0)
  );
</script>

<div class="pool-stats">
  <!-- Primary stats -->
  <div class="stats-grid">
    <div class="stat-card">
      <span class="stat-value mono">{stats.matter_count}</span>
      <span class="stat-label">Matter</span>
    </div>
    <div class="stat-card">
      <span class="stat-value mono">{stats.synthesis_count}</span>
      <span class="stat-label">Synthesis</span>
    </div>
    <div class="stat-card toxicity">
      <span class="stat-value mono">{stats.avg_toxicity.toFixed(1)}</span>
      <span class="stat-label">Avg Toxicity</span>
    </div>
    <div class="stat-card nutrient">
      <span class="stat-value mono">{stats.avg_nutrient.toFixed(1)}</span>
      <span class="stat-label">Avg Nutrient</span>
    </div>
  </div>

  <!-- Layer distribution -->
  {#if totalLayers > 0}
    <div class="distribution-section">
      <h4 class="distribution-title">Layer Distribution</h4>
      <div class="distribution-bars">
        {#each Object.entries(stats.layer_distribution) as [layer, count]}
          <div class="distribution-item">
            <div class="distribution-header">
              <span class="distribution-label">{layer}</span>
              <span class="distribution-count mono">{count}</span>
            </div>
            <div class="distribution-bar-bg">
              <div
                class="distribution-bar"
                style="width: {(count / totalLayers) * 100}%"
              ></div>
            </div>
          </div>
        {/each}
      </div>
    </div>
  {/if}

  <!-- Decay distribution -->
  {#if Object.keys(stats.decay_distribution).length > 0}
    <div class="distribution-section">
      <h4 class="distribution-title">Decay States</h4>
      <div class="decay-chips">
        {#each Object.entries(stats.decay_distribution) as [state, count]}
          <span class="decay-chip {state}">
            {state}: {count}
          </span>
        {/each}
      </div>
    </div>
  {/if}
</div>

<style>
  .pool-stats {
    display: flex;
    flex-direction: column;
    gap: var(--space-6);
  }

  .stats-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: var(--space-3);
  }

  .stat-card {
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: var(--space-4);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    text-align: center;
  }

  .stat-value {
    font-size: var(--text-2xl);
    color: var(--text-primary);
    line-height: 1;
  }

  .stat-label {
    font-size: var(--text-xs);
    color: var(--text-muted);
    margin-top: var(--space-1);
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
  }

  .stat-card.toxicity .stat-value {
    color: var(--glow-amber);
  }

  .stat-card.nutrient .stat-value {
    color: var(--glow-cyan);
  }

  .distribution-section {
    display: flex;
    flex-direction: column;
    gap: var(--space-3);
  }

  .distribution-title {
    font-size: var(--text-xs);
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
    color: var(--text-muted);
  }

  .distribution-bars {
    display: flex;
    flex-direction: column;
    gap: var(--space-2);
  }

  .distribution-item {
    display: flex;
    flex-direction: column;
    gap: var(--space-1);
  }

  .distribution-header {
    display: flex;
    justify-content: space-between;
    font-size: var(--text-xs);
  }

  .distribution-label {
    color: var(--text-secondary);
    text-transform: capitalize;
  }

  .distribution-count {
    color: var(--text-muted);
  }

  .distribution-bar-bg {
    height: 4px;
    background: var(--surface-2);
    border-radius: 2px;
    overflow: hidden;
  }

  .distribution-bar {
    height: 100%;
    background: var(--glow-cyan);
    border-radius: 2px;
    transition: width var(--duration-slow) var(--ease-water);
  }

  .decay-chips {
    display: flex;
    gap: var(--space-2);
    flex-wrap: wrap;
  }

  .decay-chip {
    font-size: var(--text-xs);
    padding: var(--space-1) var(--space-2);
    border-radius: var(--radius-sm);
    text-transform: capitalize;
  }

  .decay-chip.fresh {
    background: rgba(65, 181, 160, 0.2);
    color: var(--glow-teal);
  }

  .decay-chip.composting {
    background: rgba(230, 169, 89, 0.2);
    color: var(--glow-amber);
  }

  .decay-chip.inert {
    background: var(--surface-2);
    color: var(--text-muted);
  }
</style>
