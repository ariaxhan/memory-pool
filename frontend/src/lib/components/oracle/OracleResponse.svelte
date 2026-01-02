<script lang="ts">
  import type { OracleResponse, OracleModeConfig } from '$lib/stores/oracle';

  interface EntryPreview {
    id: string;
    timestamp_actual: string;
    toxicity: number;
    raw: string;
  }

  interface Props {
    response: OracleResponse | null;
    loading?: boolean;
    error?: string | null;
    modeConfig: OracleModeConfig;
  }

  let { response, loading = false, error = null, modeConfig }: Props = $props();

  let entries = $derived((response?.entries || []) as EntryPreview[]);

  let formattedTime = $derived(
    response?.generated_at
      ? new Date(response.generated_at).toLocaleString('en-US', {
          month: 'short',
          day: 'numeric',
          hour: 'numeric',
          minute: '2-digit'
        })
      : ''
  );
</script>

<div class="oracle-response">
  {#if loading}
    <div class="loading-state">
      <div class="spinner"></div>
      <p class="loading-text">Oracle is analyzing...</p>
      <p class="loading-hint">Excavating patterns from the pool</p>
    </div>
  {:else if error}
    <div class="error-state">
      <span class="error-icon">!</span>
      <p class="error-text">{error}</p>
    </div>
  {:else if response}
    <div class="response-card" style="--mode-color: {modeConfig.color}">
      <header class="response-header">
        <div class="mode-badge">
          <span class="mode-icon">{modeConfig.icon}</span>
          <span class="mode-label">{modeConfig.label}</span>
        </div>
        <time class="response-time mono">{formattedTime}</time>
      </header>

      <div class="response-content">
        {response.analysis}
      </div>

      {#if entries.length > 0}
        <details class="entries-details">
          <summary class="entries-summary mono">
            {entries.length} entries analyzed
          </summary>
          <div class="entries-list">
            {#each entries.slice(0, 5) as entry}
              <div class="entry-preview">
                <span class="entry-id mono">{entry.id}</span>
                <span class="entry-date mono">{entry.timestamp_actual}</span>
                <span class="entry-tox" style="color: var(--toxicity-{entry.toxicity || 0})">
                  T:{entry.toxicity}
                </span>
                <p class="entry-raw">{entry.raw?.slice(0, 100)}...</p>
              </div>
            {/each}
          </div>
        </details>
      {/if}
    </div>
  {:else}
    <div class="empty-state">
      <p class="empty-text">Select a target and run analysis</p>
      <p class="empty-hint">{modeConfig.description}</p>
    </div>
  {/if}
</div>

<style>
  .oracle-response {
    min-height: 200px;
  }

  /* Loading state */
  .loading-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: var(--space-12);
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
  }

  .spinner {
    width: 24px;
    height: 24px;
    border: 2px solid var(--border-subtle);
    border-top-color: var(--glow-cyan);
    border-radius: 50%;
    margin-bottom: var(--space-4);
    animation: spin 1.2s linear infinite;
  }

  @keyframes spin {
    to {
      transform: rotate(360deg);
    }
  }

  .loading-text {
    font-size: var(--text-sm);
    color: var(--text-primary);
    margin: 0 0 var(--space-2);
  }

  .loading-hint {
    font-size: var(--text-xs);
    color: var(--text-muted);
    margin: 0;
  }

  /* Error state */
  .error-state {
    display: flex;
    align-items: flex-start;
    gap: var(--space-3);
    padding: var(--space-6);
    background: rgba(232, 90, 90, 0.1);
    border: 1px solid var(--glow-coral);
    border-radius: var(--radius-md);
  }

  .error-icon {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 24px;
    height: 24px;
    background: var(--glow-coral);
    color: var(--void-0);
    font-weight: 600;
    font-size: var(--text-sm);
    border-radius: 50%;
    flex-shrink: 0;
  }

  .error-text {
    font-size: var(--text-sm);
    color: var(--glow-coral);
    margin: 0;
    line-height: var(--leading-relaxed);
  }

  /* Response card */
  .response-card {
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-left: 3px solid var(--mode-color, var(--glow-cyan));
    border-radius: var(--radius-md);
    overflow: hidden;
  }

  .response-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: var(--space-4) var(--space-6);
    border-bottom: 1px solid var(--border-subtle);
    background: var(--void-3);
  }

  .mode-badge {
    display: flex;
    align-items: center;
    gap: var(--space-2);
  }

  .mode-icon {
    font-family: var(--font-mono);
    font-size: var(--text-xs);
    font-weight: 600;
    color: var(--mode-color, var(--glow-cyan));
    background: rgba(92, 207, 230, 0.1);
    padding: var(--space-1) var(--space-2);
    border-radius: var(--radius-sm);
  }

  .mode-label {
    font-size: var(--text-sm);
    font-weight: 500;
    color: var(--text-primary);
  }

  .response-time {
    font-size: var(--text-xs);
    color: var(--text-muted);
  }

  .response-content {
    padding: var(--space-6);
    font-size: var(--text-sm);
    line-height: var(--leading-relaxed);
    color: var(--text-secondary);
    white-space: pre-wrap;
  }

  /* Entries details */
  .entries-details {
    border-top: 1px solid var(--border-subtle);
  }

  .entries-summary {
    padding: var(--space-3) var(--space-6);
    font-size: var(--text-xs);
    color: var(--text-muted);
    cursor: pointer;
    user-select: none;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .entries-summary:hover {
    background: var(--void-3);
    color: var(--text-secondary);
  }

  .entries-list {
    padding: 0 var(--space-6) var(--space-6);
    display: flex;
    flex-direction: column;
    gap: var(--space-3);
  }

  .entry-preview {
    padding: var(--space-3);
    background: var(--void-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    display: grid;
    grid-template-columns: auto auto auto 1fr;
    gap: var(--space-2) var(--space-3);
    align-items: baseline;
  }

  .entry-id {
    font-size: var(--text-xs);
    color: var(--glow-cyan);
  }

  .entry-date {
    font-size: var(--text-xs);
    color: var(--text-muted);
  }

  .entry-tox {
    font-size: var(--text-xs);
    font-weight: 500;
  }

  .entry-raw {
    grid-column: 1 / -1;
    font-size: var(--text-xs);
    color: var(--text-secondary);
    margin: 0;
    line-height: var(--leading-normal);
  }

  /* Empty state */
  .empty-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: var(--space-12);
    background: var(--void-2);
    border: 1px dashed var(--border-subtle);
    border-radius: var(--radius-md);
    text-align: center;
  }

  .empty-text {
    font-size: var(--text-sm);
    color: var(--text-secondary);
    margin: 0 0 var(--space-2);
  }

  .empty-hint {
    font-size: var(--text-xs);
    color: var(--text-muted);
    margin: 0;
  }

  .mono {
    font-family: var(--font-mono);
  }
</style>
