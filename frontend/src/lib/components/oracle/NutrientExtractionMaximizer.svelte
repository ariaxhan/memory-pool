<script lang="ts">
  import OracleResponse from './OracleResponse.svelte';
  import {
    oracleStats,
    oracleResponse,
    oracleLoading,
    oracleError,
    runNutrientAnalysis,
    ORACLE_MODES
  } from '$lib/stores/oracle';

  const modeConfig = ORACLE_MODES.find((m) => m.id === 'nutrient')!;

  let selectedEntry = $state('');

  let compressedInsights = $derived($oracleStats?.nutrient_compressed || []);

  async function handleAnalyze() {
    if (selectedEntry) {
      await runNutrientAnalysis(selectedEntry);
    }
  }
</script>

<div class="nutrient-extractor">
  <div class="controls-panel">
    <h3 class="section-title">Insight Expansion</h3>
    <p class="section-desc">Select a high-nutrient entry to extract more value</p>

    <div class="controls-row">
      <select
        class="entry-select"
        bind:value={selectedEntry}
      >
        <option value="">Select an entry...</option>
        {#each compressedInsights as entry}
          <option value={entry.id}>
            [{entry.id}] {entry.preview}...
          </option>
        {/each}
      </select>

      <button
        class="analyze-btn"
        onclick={handleAnalyze}
        disabled={!selectedEntry || $oracleLoading}
      >
        {$oracleLoading ? 'Extracting...' : 'Extract More'}
      </button>
    </div>
  </div>

  <!-- Compressed insights grid -->
  <div class="insights-grid">
    {#each compressedInsights.slice(0, 9) as entry}
      <button
        class="insight-card"
        class:selected={selectedEntry === entry.id}
        onclick={() => (selectedEntry = entry.id)}
      >
        <div class="insight-header">
          <span class="insight-id mono">{entry.id}</span>
          <span
            class="insight-nutrient mono"
            style="color: var(--nutrient-{entry.nutrient})"
          >
            N:{entry.nutrient}
          </span>
        </div>
        <p class="insight-preview">{entry.preview}</p>
        <div class="insight-meta mono">
          <span>{entry.layers}</span>
          <span>{entry.date}</span>
        </div>
      </button>
    {/each}
  </div>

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
  .nutrient-extractor {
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
    gap: var(--space-3);
    flex-wrap: wrap;
  }

  .entry-select {
    flex: 1;
    min-width: 300px;
    padding: var(--space-2) var(--space-3);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-primary);
    font-size: var(--text-sm);
    cursor: pointer;
  }

  .entry-select:focus {
    outline: none;
    border-color: var(--glow-teal);
  }

  .analyze-btn {
    padding: var(--space-2) var(--space-4);
    background: var(--surface-2);
    border: 1px solid var(--glow-teal);
    border-radius: var(--radius-md);
    color: var(--glow-teal);
    font-size: var(--text-sm);
    font-weight: 500;
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .analyze-btn:hover:not(:disabled) {
    background: rgba(65, 181, 160, 0.1);
  }

  .analyze-btn:disabled {
    opacity: 0.4;
    cursor: not-allowed;
  }

  .insights-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
    gap: var(--space-3);
  }

  .insight-card {
    padding: var(--space-3);
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    cursor: pointer;
    text-align: left;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .insight-card:hover {
    border-color: var(--glow-teal);
    background: rgba(65, 181, 160, 0.05);
  }

  .insight-card.selected {
    border-color: var(--glow-teal);
    background: rgba(65, 181, 160, 0.1);
  }

  .insight-header {
    display: flex;
    justify-content: space-between;
    margin-bottom: var(--space-2);
  }

  .insight-id {
    font-size: var(--text-xs);
    color: var(--glow-teal);
  }

  .insight-nutrient {
    font-size: var(--text-xs);
    font-weight: 500;
  }

  .insight-preview {
    font-size: var(--text-sm);
    color: var(--text-secondary);
    line-height: var(--leading-normal);
    margin: 0 0 var(--space-2);
  }

  .insight-meta {
    display: flex;
    justify-content: space-between;
    font-size: var(--text-xs);
    color: var(--text-muted);
  }

  .response-section {
    margin-top: var(--space-2);
  }

  .mono {
    font-family: var(--font-mono);
  }
</style>
