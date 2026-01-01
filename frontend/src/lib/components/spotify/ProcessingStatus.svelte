<script lang="ts">
  import {
    processingStage,
    processingProgress,
    processingCurrentDay,
    processingError,
    cancelProcessing
  } from '$lib/stores/spotify';

  const stageLabels: Record<string, string> = {
    starting: 'Initializing...',
    fetching: 'Fetching tracks...',
    fetching_features: 'Getting audio features...',
    parsing: 'Parsing history...',
    aggregating: 'Aggregating by day...',
    analyzing: 'Analyzing patterns...',
    synthesizing: 'Generating synthesis...'
  };

  let stageLabel = $derived(
    $processingStage ? stageLabels[$processingStage] || $processingStage : 'Processing...'
  );

  let progressPercent = $derived(Math.round($processingProgress * 100));
</script>

<div class="processing-status">
  <div class="header">
    <h3>Processing</h3>
    <button class="cancel-button" onclick={cancelProcessing}>Cancel</button>
  </div>

  <div class="progress-bar">
    <div
      class="progress-fill"
      style="width: {progressPercent}%"
    ></div>
  </div>

  <div class="status-info">
    <span class="stage">{stageLabel}</span>
    <span class="percent">{progressPercent}%</span>
  </div>

  {#if $processingCurrentDay}
    <p class="current-day">Analyzing: {$processingCurrentDay}</p>
  {/if}

  {#if $processingError}
    <p class="error">{$processingError}</p>
  {/if}
</div>

<style>
  .processing-status {
    padding: var(--space-6);
    background: var(--surface-1);
    border: 1px solid var(--glow-teal);
    border-radius: var(--radius-lg);
    box-shadow: var(--shadow-glow-sm) var(--glow-teal);
  }

  .header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: var(--space-4);
  }

  h3 {
    margin: 0;
    color: var(--text-primary);
  }

  .cancel-button {
    padding: var(--space-1) var(--space-3);
    background: transparent;
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    color: var(--text-muted);
    font-size: var(--text-xs);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .cancel-button:hover {
    border-color: var(--glow-coral);
    color: var(--glow-coral);
  }

  .progress-bar {
    height: 8px;
    background: var(--void-2);
    border-radius: var(--radius-full);
    overflow: hidden;
    margin-bottom: var(--space-3);
  }

  .progress-fill {
    height: 100%;
    background: linear-gradient(90deg, var(--glow-teal), var(--glow-cyan));
    border-radius: var(--radius-full);
    transition: width var(--duration-normal) var(--ease-water);
  }

  .status-info {
    display: flex;
    justify-content: space-between;
    font-size: var(--text-sm);
  }

  .stage {
    color: var(--text-secondary);
  }

  .percent {
    color: var(--glow-teal);
    font-weight: 500;
  }

  .current-day {
    margin-top: var(--space-2);
    color: var(--text-muted);
    font-size: var(--text-xs);
    font-family: var(--font-mono);
  }

  .error {
    margin-top: var(--space-3);
    padding: var(--space-3);
    background: rgba(248, 113, 113, 0.1);
    border-radius: var(--radius-md);
    color: var(--glow-coral);
    font-size: var(--text-sm);
  }
</style>
