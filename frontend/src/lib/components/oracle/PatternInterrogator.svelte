<script lang="ts">
  import OracleResponse from './OracleResponse.svelte';
  import {
    oracleStats,
    oracleResponse,
    oracleLoading,
    oracleError,
    runPatternAnalysis,
    ORACLE_MODES
  } from '$lib/stores/oracle';

  const modeConfig = ORACLE_MODES.find((m) => m.id === 'pattern')!;

  let selectedPattern = $state('');
  let comparePeople = $state(false);

  let sortedPatterns = $derived(
    $oracleStats?.patterns?.sort((a, b) => b.count - a.count) || []
  );

  async function handleAnalyze() {
    if (selectedPattern) {
      await runPatternAnalysis(selectedPattern, comparePeople);
    }
  }
</script>

<div class="pattern-interrogator">
  <div class="controls-panel">
    <h3 class="section-title">Pattern Selection</h3>
    <p class="section-desc">Select a pattern to analyze contradictions and evolutions</p>

    <div class="controls-row">
      <select
        class="pattern-select"
        bind:value={selectedPattern}
      >
        <option value="">Select a pattern...</option>
        {#each sortedPatterns as pattern}
          <option value={pattern.tag}>
            {pattern.tag.replace('pattern:', '')} ({pattern.count})
          </option>
        {/each}
      </select>

      <label class="compare-toggle">
        <input type="checkbox" bind:checked={comparePeople} />
        <span>Compare across people</span>
      </label>

      <button
        class="analyze-btn"
        onclick={handleAnalyze}
        disabled={!selectedPattern || $oracleLoading}
      >
        {$oracleLoading ? 'Analyzing...' : 'Interrogate'}
      </button>
    </div>
  </div>

  {#if selectedPattern}
    {@const pattern = sortedPatterns.find((p) => p.tag === selectedPattern)}
    {#if pattern}
      <div class="pattern-info">
        <div class="info-stat">
          <span class="stat-label mono">Occurrences</span>
          <span class="stat-value">{pattern.count}</span>
        </div>
        <div class="info-stat">
          <span class="stat-label mono">People</span>
          <span class="stat-value">{pattern.people.join(', ') || 'None tagged'}</span>
        </div>
      </div>
    {/if}
  {/if}

  <!-- Pattern list preview -->
  <div class="patterns-grid">
    {#each sortedPatterns.slice(0, 12) as pattern}
      <button
        class="pattern-chip"
        class:selected={selectedPattern === pattern.tag}
        onclick={() => (selectedPattern = pattern.tag)}
      >
        <span class="chip-name">{pattern.tag.replace('pattern:', '')}</span>
        <span class="chip-count mono">{pattern.count}</span>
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
  .pattern-interrogator {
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
    align-items: center;
  }

  .pattern-select {
    flex: 1;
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
    border-color: var(--glow-violet);
  }

  .compare-toggle {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    font-size: var(--text-sm);
    color: var(--text-secondary);
    cursor: pointer;
  }

  .compare-toggle input {
    accent-color: var(--glow-violet);
  }

  .analyze-btn {
    padding: var(--space-2) var(--space-4);
    background: var(--surface-2);
    border: 1px solid var(--glow-violet);
    border-radius: var(--radius-md);
    color: var(--glow-violet);
    font-size: var(--text-sm);
    font-weight: 500;
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .analyze-btn:hover:not(:disabled) {
    background: rgba(157, 124, 216, 0.1);
  }

  .analyze-btn:disabled {
    opacity: 0.4;
    cursor: not-allowed;
  }

  .pattern-info {
    display: flex;
    gap: var(--space-6);
    padding: var(--space-4);
    background: var(--void-2);
    border: 1px solid var(--glow-violet);
    border-radius: var(--radius-md);
  }

  .info-stat {
    display: flex;
    flex-direction: column;
    gap: var(--space-1);
  }

  .stat-label {
    font-size: var(--text-xs);
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
  }

  .stat-value {
    font-size: var(--text-sm);
    color: var(--text-primary);
  }

  .patterns-grid {
    display: flex;
    flex-wrap: wrap;
    gap: var(--space-2);
  }

  .pattern-chip {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    padding: var(--space-2) var(--space-3);
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .pattern-chip:hover {
    border-color: var(--glow-violet);
    background: rgba(157, 124, 216, 0.05);
  }

  .pattern-chip.selected {
    border-color: var(--glow-violet);
    background: rgba(157, 124, 216, 0.1);
  }

  .chip-name {
    font-size: var(--text-xs);
    color: var(--text-secondary);
  }

  .chip-count {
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
