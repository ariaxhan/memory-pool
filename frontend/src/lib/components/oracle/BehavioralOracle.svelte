<script lang="ts">
  import OracleResponse from './OracleResponse.svelte';
  import {
    oracleResponse,
    oracleLoading,
    oracleError,
    runBehavioralAnalysis,
    ORACLE_MODES
  } from '$lib/stores/oracle';

  const modeConfig = ORACLE_MODES.find((m) => m.id === 'behavioral')!;

  let decisionKeyword = $state('');

  const suggestedKeywords = [
    'decision', 'chose', 'commitment', 'boundaries', 'closure',
    'relationship', 'breakup', 'move', 'job', 'quit'
  ];

  async function handleAnalyze() {
    await runBehavioralAnalysis(decisionKeyword || undefined);
  }
</script>

<div class="behavioral-oracle">
  <div class="controls-panel">
    <h3 class="section-title">Behavioral Prediction</h3>
    <p class="section-desc">Analyze decision patterns to predict future behavior</p>

    <div class="controls-row">
      <input
        type="text"
        class="keyword-input"
        placeholder="Enter decision keyword (optional)..."
        bind:value={decisionKeyword}
      />

      <button
        class="analyze-btn"
        onclick={handleAnalyze}
        disabled={$oracleLoading}
      >
        {$oracleLoading ? 'Predicting...' : 'Predict'}
      </button>
    </div>

    <div class="suggested-keywords">
      {#each suggestedKeywords as keyword}
        <button
          class="keyword-chip"
          class:selected={decisionKeyword === keyword}
          onclick={() => (decisionKeyword = keyword)}
        >
          {keyword}
        </button>
      {/each}
    </div>
  </div>

  <div class="oracle-info">
    <div class="info-card">
      <h4 class="info-title">How it works</h4>
      <ul class="info-list">
        <li>Finds decision moments in your archive</li>
        <li>Traces outcomes 30-90 days after decisions</li>
        <li>Identifies recurring behavioral patterns</li>
        <li>Generates divergence prompts for acting differently</li>
      </ul>
    </div>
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
  .behavioral-oracle {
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
    margin-bottom: var(--space-4);
  }

  .keyword-input {
    flex: 1;
    min-width: 200px;
    padding: var(--space-2) var(--space-3);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-primary);
    font-size: var(--text-sm);
  }

  .keyword-input::placeholder {
    color: var(--text-ghost);
  }

  .keyword-input:focus {
    outline: none;
    border-color: var(--glow-blue);
  }

  .analyze-btn {
    padding: var(--space-2) var(--space-4);
    background: var(--surface-2);
    border: 1px solid var(--glow-blue);
    border-radius: var(--radius-md);
    color: var(--glow-blue);
    font-size: var(--text-sm);
    font-weight: 500;
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .analyze-btn:hover:not(:disabled) {
    background: rgba(107, 159, 255, 0.1);
  }

  .analyze-btn:disabled {
    opacity: 0.4;
    cursor: not-allowed;
  }

  .suggested-keywords {
    display: flex;
    flex-wrap: wrap;
    gap: var(--space-2);
  }

  .keyword-chip {
    padding: var(--space-1) var(--space-3);
    background: var(--void-3);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    color: var(--text-secondary);
    font-size: var(--text-xs);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .keyword-chip:hover {
    border-color: var(--glow-blue);
    color: var(--glow-blue);
  }

  .keyword-chip.selected {
    border-color: var(--glow-blue);
    background: rgba(107, 159, 255, 0.1);
    color: var(--glow-blue);
  }

  .oracle-info {
    display: flex;
    gap: var(--space-4);
  }

  .info-card {
    flex: 1;
    padding: var(--space-4);
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
  }

  .info-title {
    font-size: var(--text-sm);
    font-weight: 500;
    color: var(--text-secondary);
    margin: 0 0 var(--space-3);
  }

  .info-list {
    margin: 0;
    padding-left: var(--space-4);
    font-size: var(--text-sm);
    color: var(--text-muted);
    line-height: var(--leading-relaxed);
  }

  .info-list li {
    margin-bottom: var(--space-1);
  }

  .response-section {
    margin-top: var(--space-2);
  }
</style>
