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
      <div class="mystical-spinner">
        <div class="spinner-orb"></div>
        <div class="spinner-orb"></div>
        <div class="spinner-orb"></div>
      </div>
      <p class="loading-text">✦ The Oracle speaks ✦</p>
      <p class="loading-hint">Channeling wisdom from the depths</p>
    </div>
  {:else if error}
    <div class="error-state">
      <span class="error-icon">⚠</span>
      <div class="error-content">
        <p class="error-title">The Oracle is silent</p>
        <p class="error-text">{error}</p>
      </div>
    </div>
  {:else if response}
    <div class="response-card" style="--mode-color: {modeConfig.color}">
      <div class="card-glow"></div>
      
      <header class="response-header">
        <div class="header-ornament">✦</div>
        <div class="mode-badge">
          <span class="mode-icon">{modeConfig.icon}</span>
          <span class="mode-label">{modeConfig.label}</span>
        </div>
        <time class="response-time mono">{formattedTime}</time>
        <div class="header-ornament">✦</div>
      </header>

      <div class="response-content">
        <div class="content-ornament">◈</div>
        <div class="analysis-text">{response.analysis}</div>
      </div>

      {#if entries.length > 0}
        <details class="entries-details">
          <summary class="entries-summary">
            <span class="summary-icon">◇</span>
            <span class="summary-text">{entries.length} memories examined</span>
            <span class="summary-arrow">▼</span>
          </summary>
          <div class="entries-list">
            {#each entries.slice(0, 5) as entry}
              <div class="entry-preview">
                <div class="entry-header">
                  <span class="entry-id mono">{entry.id}</span>
                  <span class="entry-date mono">{entry.timestamp_actual}</span>
                  <span class="entry-tox" style="color: var(--toxicity-{entry.toxicity || 0})">
                    ◉ {entry.toxicity}
                  </span>
                </div>
                <p class="entry-raw">{entry.raw?.slice(0, 120)}...</p>
              </div>
            {/each}
          </div>
        </details>
      {/if}
    </div>
  {:else}
    <div class="empty-state">
      <div class="empty-symbol">◇</div>
      <p class="empty-text">The Oracle awaits your query</p>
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
    background: radial-gradient(circle at center, var(--void-2) 0%, var(--void-1) 100%);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-lg);
  }

  .mystical-spinner {
    position: relative;
    width: 80px;
    height: 80px;
    margin-bottom: var(--space-6);
  }

  .spinner-orb {
    position: absolute;
    top: 50%;
    left: 50%;
    width: 12px;
    height: 12px;
    background: var(--glow-cyan);
    border-radius: 50%;
    box-shadow: 0 0 20px var(--glow-cyan);
    animation: orbit 2s linear infinite;
  }

  .spinner-orb:nth-child(1) {
    animation-delay: 0s;
  }

  .spinner-orb:nth-child(2) {
    animation-delay: 0.66s;
    background: var(--glow-violet);
    box-shadow: 0 0 20px var(--glow-violet);
  }

  .spinner-orb:nth-child(3) {
    animation-delay: 1.33s;
    background: var(--glow-amber);
    box-shadow: 0 0 20px var(--glow-amber);
  }

  @keyframes orbit {
    0% {
      transform: translate(-50%, -50%) rotate(0deg) translateX(30px) rotate(0deg);
    }
    100% {
      transform: translate(-50%, -50%) rotate(360deg) translateX(30px) rotate(-360deg);
    }
  }

  .loading-text {
    font-size: var(--text-base);
    color: var(--glow-cyan);
    margin: 0 0 var(--space-2);
    letter-spacing: var(--tracking-wide);
    text-shadow: 0 0 12px var(--glow-cyan);
  }

  .loading-hint {
    font-size: var(--text-sm);
    color: var(--text-muted);
    font-style: italic;
    margin: 0;
  }

  /* Error state */
  .error-state {
    display: flex;
    align-items: center;
    gap: var(--space-4);
    padding: var(--space-8);
    background: radial-gradient(circle at center, rgba(232, 90, 90, 0.15) 0%, rgba(232, 90, 90, 0.05) 100%);
    border: 2px solid var(--glow-coral);
    border-radius: var(--radius-lg);
    text-align: center;
  }

  .error-icon {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 48px;
    height: 48px;
    background: transparent;
    color: var(--glow-coral);
    font-size: var(--text-2xl);
    flex-shrink: 0;
    text-shadow: 0 0 20px var(--glow-coral);
  }

  .error-content {
    flex: 1;
  }

  .error-title {
    font-size: var(--text-base);
    color: var(--glow-coral);
    font-weight: 500;
    margin: 0 0 var(--space-2);
    letter-spacing: var(--tracking-wide);
  }

  .error-text {
    font-size: var(--text-sm);
    color: var(--text-secondary);
    margin: 0;
    line-height: var(--leading-relaxed);
    font-style: italic;
  }

  /* Response card */
  .response-card {
    background: linear-gradient(135deg, var(--void-2) 0%, var(--void-3) 100%);
    border: 2px solid var(--mode-color, var(--glow-cyan));
    border-radius: var(--radius-lg);
    overflow: hidden;
    position: relative;
    box-shadow: 
      0 0 40px rgba(0, 0, 0, 0.5),
      0 0 60px var(--mode-color),
      inset 0 0 30px rgba(0, 0, 0, 0.3);
    animation: card-appear 0.6s var(--ease-water);
  }

  @keyframes card-appear {
    from {
      opacity: 0;
      transform: scale(0.95);
    }
    to {
      opacity: 1;
      transform: scale(1);
    }
  }

  .card-glow {
    position: absolute;
    inset: 8px;
    border: 1px solid var(--mode-color);
    border-radius: var(--radius-md);
    opacity: 0.3;
    pointer-events: none;
  }

  .response-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: var(--space-6);
    border-bottom: 1px solid var(--mode-color);
    background: rgba(0, 0, 0, 0.2);
    position: relative;
  }

  .header-ornament {
    color: var(--mode-color);
    font-size: var(--text-sm);
    opacity: 0.6;
    text-shadow: 0 0 8px var(--mode-color);
  }

  .mode-badge {
    display: flex;
    align-items: center;
    gap: var(--space-3);
    flex: 1;
    justify-content: center;
  }

  .mode-icon {
    font-family: var(--font-mono);
    font-size: var(--text-lg);
    font-weight: 600;
    color: var(--mode-color);
    text-shadow: 0 0 12px var(--mode-color);
  }

  .mode-label {
    font-size: var(--text-base);
    font-weight: 500;
    color: var(--mode-color);
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
  }

  .response-time {
    font-size: var(--text-xs);
    color: var(--text-muted);
    position: absolute;
    bottom: var(--space-2);
    right: var(--space-4);
  }

  .response-content {
    padding: var(--space-8);
    font-size: var(--text-sm);
    line-height: var(--leading-relaxed);
    color: var(--text-secondary);
    white-space: pre-wrap;
    position: relative;
  }

  .content-ornament {
    position: absolute;
    top: var(--space-4);
    left: 50%;
    transform: translateX(-50%);
    color: var(--mode-color);
    font-size: var(--text-xl);
    opacity: 0.3;
    text-shadow: 0 0 12px var(--mode-color);
  }

  .analysis-text {
    padding-top: var(--space-6);
  }

  /* Entries details */
  .entries-details {
    border-top: 1px solid var(--mode-color);
    margin-top: var(--space-4);
  }

  .entries-summary {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: var(--space-2);
    padding: var(--space-4) var(--space-6);
    font-size: var(--text-sm);
    color: var(--text-muted);
    cursor: pointer;
    user-select: none;
    transition: all var(--duration-fast) var(--ease-water);
    background: rgba(0, 0, 0, 0.2);
  }

  .entries-summary:hover {
    background: rgba(0, 0, 0, 0.3);
    color: var(--mode-color);
  }

  .summary-icon {
    font-size: var(--text-base);
    color: var(--mode-color);
  }

  .summary-text {
    font-style: italic;
  }

  .summary-arrow {
    font-size: var(--text-xs);
    transition: transform 0.3s var(--ease-water);
  }

  .entries-details[open] .summary-arrow {
    transform: rotate(180deg);
  }

  .entries-list {
    padding: var(--space-6);
    display: flex;
    flex-direction: column;
    gap: var(--space-4);
    background: rgba(0, 0, 0, 0.2);
  }

  .entry-preview {
    padding: var(--space-4);
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    transition: all 0.3s var(--ease-water);
  }

  .entry-preview:hover {
    border-color: var(--mode-color);
    background: var(--void-3);
  }

  .entry-header {
    display: flex;
    align-items: center;
    gap: var(--space-3);
    margin-bottom: var(--space-2);
    flex-wrap: wrap;
  }

  .entry-id {
    font-size: var(--text-xs);
    color: var(--mode-color);
    font-weight: 500;
  }

  .entry-date {
    font-size: var(--text-xs);
    color: var(--text-muted);
  }

  .entry-tox {
    font-size: var(--text-xs);
    font-weight: 500;
    display: flex;
    align-items: center;
    gap: var(--space-1);
  }

  .entry-raw {
    font-size: var(--text-sm);
    color: var(--text-secondary);
    margin: 0;
    line-height: var(--leading-relaxed);
    font-style: italic;
  }

  /* Empty state */
  .empty-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: var(--space-12);
    background: radial-gradient(circle at center, var(--void-2) 0%, var(--void-1) 100%);
    border: 2px dashed var(--border-subtle);
    border-radius: var(--radius-lg);
    text-align: center;
  }

  .empty-symbol {
    font-size: 4rem;
    color: var(--border-subtle);
    margin-bottom: var(--space-4);
    opacity: 0.5;
  }

  .empty-text {
    font-size: var(--text-base);
    color: var(--text-secondary);
    margin: 0 0 var(--space-2);
    letter-spacing: var(--tracking-wide);
  }

  .empty-hint {
    font-size: var(--text-sm);
    color: var(--text-muted);
    font-style: italic;
    margin: 0;
  }

  .mono {
    font-family: var(--font-mono);
  }

  /* Responsive */
  @media (max-width: 768px) {
    .response-header {
      flex-direction: column;
      gap: var(--space-3);
    }

    .header-ornament {
      display: none;
    }

    .response-time {
      position: static;
      margin-top: var(--space-2);
    }

    .entry-header {
      flex-direction: column;
      align-items: flex-start;
    }
  }
</style>
