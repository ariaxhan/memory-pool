<script lang="ts">
  import type { PoolState, DistressAnalysis } from '$lib/stores/pool';
  import { distressAnalysis, distressLoading, fetchDistressAnalysis } from '$lib/stores/pool';

  let { state }: { state: PoolState } = $props();

  const signals = $derived(
    state.distress_signals
      ? state.distress_signals.split(';').map(s => s.trim()).filter(Boolean)
      : []
  );

  const contamination = $derived(
    state.contamination ? state.contamination.trim() : null
  );

  const hasDistress = $derived(
    (signals.length > 0 && state.distress_signals !== 'None detected') ||
    (contamination && contamination !== 'None detected')
  );

  function handleAnalyze() {
    fetchDistressAnalysis();
  }
</script>

<div class="distress-signals">
  {#if !hasDistress}
    <div class="no-distress">
      <span class="status-icon">◈</span>
      <p>No distress signals detected</p>
      <span class="muted">The pool is stable</span>
    </div>
  {:else}
    {#if signals.length > 0 && state.distress_signals !== 'None detected'}
      <ul class="signal-list">
        {#each signals as signal}
          <li class="signal-item">
            <span class="signal-icon">⚠</span>
            <span class="signal-text">{signal}</span>
          </li>
        {/each}
      </ul>
    {/if}

    {#if contamination && contamination !== 'None detected'}
      <div class="contamination-warning">
        <span class="contamination-icon">☣</span>
        <div class="contamination-content">
          <span class="contamination-label">Contamination</span>
          <span class="contamination-text">{contamination}</span>
        </div>
      </div>
    {/if}

    <!-- LLM Analysis Section -->
    <div class="analysis-section">
      <div class="analysis-header">
        <button
          class="analyze-btn"
          onclick={handleAnalyze}
          disabled={$distressLoading}
        >
          {$distressLoading ? 'Analyzing...' : $distressAnalysis ? 'Refresh Analysis' : 'Analyze Signals'}
        </button>
      </div>

      {#if $distressAnalysis}
        <div class="analysis-content">
          <p class="analysis-text">{$distressAnalysis.analysis}</p>
          {#if $distressAnalysis.error}
            <p class="analysis-error">{$distressAnalysis.error}</p>
          {/if}
        </div>
      {/if}
    </div>
  {/if}
</div>

<style>
  .distress-signals {
    display: flex;
    flex-direction: column;
    gap: var(--space-4);
  }

  .no-distress {
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: var(--space-4);
    text-align: center;
    color: var(--text-secondary);
  }

  .status-icon {
    font-size: var(--text-2xl);
    color: var(--glow-teal);
    margin-bottom: var(--space-2);
  }

  .no-distress p {
    color: var(--glow-teal);
    font-weight: 500;
  }

  .signal-list {
    list-style: none;
    display: flex;
    flex-direction: column;
    gap: var(--space-2);
  }

  .signal-item {
    display: flex;
    align-items: flex-start;
    gap: var(--space-3);
    padding: var(--space-3);
    background: rgba(230, 169, 89, 0.1);
    border: 1px solid rgba(230, 169, 89, 0.2);
    border-radius: var(--radius-md);
    animation: pulse-warning 3s var(--ease-water) infinite;
  }

  @keyframes pulse-warning {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.8; }
  }

  .signal-icon {
    color: var(--glow-amber);
    font-size: var(--text-sm);
    flex-shrink: 0;
  }

  .signal-text {
    font-size: var(--text-sm);
    color: var(--text-primary);
  }

  .contamination-warning {
    display: flex;
    align-items: flex-start;
    gap: var(--space-3);
    padding: var(--space-4);
    background: rgba(232, 90, 90, 0.1);
    border: 1px solid rgba(232, 90, 90, 0.3);
    border-radius: var(--radius-md);
    animation: pulse-danger 2s var(--ease-water) infinite;
  }

  @keyframes pulse-danger {
    0%, 100% { box-shadow: 0 0 0 0 rgba(232, 90, 90, 0.2); }
    50% { box-shadow: 0 0 20px 0 rgba(232, 90, 90, 0.3); }
  }

  .contamination-icon {
    color: var(--glow-coral);
    font-size: var(--text-lg);
    flex-shrink: 0;
  }

  .contamination-content {
    display: flex;
    flex-direction: column;
    gap: var(--space-1);
  }

  .contamination-label {
    font-size: var(--text-xs);
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
    color: var(--glow-coral);
  }

  .contamination-text {
    font-size: var(--text-sm);
    color: var(--text-primary);
  }

  .analysis-section {
    margin-top: var(--space-4);
    padding-top: var(--space-4);
    border-top: 1px solid var(--border-subtle);
  }

  .analysis-header {
    display: flex;
    justify-content: flex-end;
    margin-bottom: var(--space-3);
  }

  .analyze-btn {
    background: var(--void-2);
    color: var(--glow-cyan);
    border: 1px solid var(--glow-cyan);
    padding: var(--space-2) var(--space-4);
    border-radius: var(--radius-md);
    font-size: var(--text-xs);
    font-weight: 500;
    letter-spacing: var(--tracking-wide);
    text-transform: uppercase;
    cursor: pointer;
    transition: all var(--duration-normal) var(--ease-water);
  }

  .analyze-btn:hover:not(:disabled) {
    background: rgba(0, 255, 255, 0.1);
    box-shadow: 0 0 16px rgba(0, 255, 255, 0.2);
  }

  .analyze-btn:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  .analysis-content {
    background: var(--void-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    padding: var(--space-4);
    animation: fade-in 0.3s var(--ease-water);
  }

  @keyframes fade-in {
    from {
      opacity: 0;
      transform: translateY(-8px);
    }
    to {
      opacity: 1;
      transform: translateY(0);
    }
  }

  .analysis-text {
    font-size: var(--text-sm);
    line-height: 1.6;
    color: var(--text-primary);
    white-space: pre-wrap;
    margin: 0;
  }

  .analysis-error {
    margin-top: var(--space-3);
    padding: var(--space-3);
    background: rgba(232, 90, 90, 0.05);
    border-left: 2px solid var(--glow-coral);
    border-radius: var(--radius-sm);
    font-size: var(--text-xs);
    color: var(--text-secondary);
  }
</style>
