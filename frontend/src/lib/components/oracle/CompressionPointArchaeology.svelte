<script lang="ts">
  import OracleResponse from './OracleResponse.svelte';
  import {
    oracleStats,
    oracleResponse,
    oracleLoading,
    oracleError,
    runCompressionAnalysis,
    ORACLE_MODES
  } from '$lib/stores/oracle';

  const modeConfig = ORACLE_MODES.find((m) => m.id === 'compression')!;

  let selectedPattern = $state('');
  let minToxicity = $state(4);

  let sortedPatterns = $derived(
    $oracleStats?.patterns?.sort((a, b) => b.count - a.count) || []
  );

  let clusters = $derived($oracleStats?.high_toxicity_clusters || []);

  async function handleAnalyze() {
    await runCompressionAnalysis(selectedPattern || undefined, minToxicity);
  }
</script>

<div class="compression-archaeology">
  <div class="controls-panel">
    <h3 class="section-title">Wound Excavation</h3>
    <p class="section-desc">Find the origins of pain patterns and trace their reactivation</p>

    <div class="controls-row">
      <div class="control-group">
        <label class="control-label mono">Min Toxicity</label>
        <input
          type="range"
          min="3"
          max="5"
          step="1"
          bind:value={minToxicity}
          class="toxicity-slider"
        />
        <span class="toxicity-value mono" style="color: var(--toxicity-{minToxicity})">{minToxicity}</span>
      </div>

      <select
        class="pattern-select"
        bind:value={selectedPattern}
      >
        <option value="">All patterns</option>
        {#each sortedPatterns as pattern}
          <option value={pattern.tag}>
            {pattern.tag.replace('pattern:', '')}
          </option>
        {/each}
      </select>

      <button
        class="analyze-btn"
        onclick={handleAnalyze}
        disabled={$oracleLoading}
      >
        {$oracleLoading ? 'Excavating...' : 'Excavate'}
      </button>
    </div>
  </div>

  <!-- High toxicity clusters -->
  {#if clusters.length > 0}
    <div class="clusters-section">
      <h4 class="clusters-title">High-Toxicity Clusters</h4>
      <div class="clusters-grid">
        {#each clusters.slice(0, 8) as cluster}
          <div class="cluster-card">
            <span class="cluster-period mono">{cluster.period}</span>
            <span class="cluster-count">{cluster.count} entries</span>
            <div class="cluster-patterns">
              {#each cluster.patterns.slice(0, 3) as p}
                <span class="cluster-pattern">{p.replace('pattern:', '')}</span>
              {/each}
            </div>
          </div>
        {/each}
      </div>
    </div>
  {/if}

  <div class="response-section">
    <OracleResponse
      response={$oracleResponse}
      loading={$oracleLoading}
      error={$oracleError}
      {modeConfig}
    />
  </div>
</div>

<style>
  .compression-archaeology {
    display: flex;
    flex-direction: column;
    gap: var(--space-6);
  }

  .controls-panel {
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    padding: var(--space-4);
  }

  .section-title {
    font-size: var(--text-base);
    font-weight: 500;
    color: var(--text-primary);
    margin: 0 0 var(--space-2);
  }

  .section-desc {
    font-size: var(--text-sm);
    color: var(--text-muted);
    margin: 0 0 var(--space-4);
  }

  .controls-row {
    display: flex;
    gap: var(--space-4);
    flex-wrap: wrap;
    align-items: flex-end;
  }

  .control-group {
    display: flex;
    flex-direction: column;
    gap: var(--space-2);
  }

  .control-label {
    font-size: var(--text-xs);
    color: var(--text-muted);
    text-transform: uppercase;
  }

  .toxicity-slider {
    width: 100px;
    accent-color: var(--glow-coral);
  }

  .toxicity-value {
    font-size: var(--text-lg);
    font-weight: 600;
  }

  .pattern-select {
    min-width: 200px;
    padding: var(--space-2) var(--space-3);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-primary);
    font-size: var(--text-sm);
    cursor: pointer;
  }

  .pattern-select:focus {
    outline: none;
    border-color: var(--glow-coral);
  }

  .analyze-btn {
    padding: var(--space-2) var(--space-4);
    background: var(--surface-2);
    border: 1px solid var(--glow-coral);
    border-radius: var(--radius-md);
    color: var(--glow-coral);
    font-size: var(--text-sm);
    font-weight: 500;
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .analyze-btn:hover:not(:disabled) {
    background: rgba(232, 90, 90, 0.1);
  }

  .analyze-btn:disabled {
    opacity: 0.4;
    cursor: not-allowed;
  }

  .clusters-section {
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    padding: var(--space-4);
  }

  .clusters-title {
    font-size: var(--text-sm);
    font-weight: 500;
    color: var(--text-secondary);
    margin: 0 0 var(--space-3);
  }

  .clusters-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
    gap: var(--space-3);
  }

  .cluster-card {
    padding: var(--space-3);
    background: var(--void-3);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
  }

  .cluster-period {
    display: block;
    font-size: var(--text-sm);
    color: var(--glow-coral);
    margin-bottom: var(--space-1);
  }

  .cluster-count {
    display: block;
    font-size: var(--text-xs);
    color: var(--text-muted);
    margin-bottom: var(--space-2);
  }

  .cluster-patterns {
    display: flex;
    flex-wrap: wrap;
    gap: var(--space-1);
  }

  .cluster-pattern {
    font-size: var(--text-xs);
    color: var(--text-ghost);
    background: var(--void-1);
    padding: var(--space-1) var(--space-2);
    border-radius: var(--radius-sm);
  }

  .response-section {
    margin-top: var(--space-2);
  }

  .mono {
    font-family: var(--font-mono);
  }
</style>
