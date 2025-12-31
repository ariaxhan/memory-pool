<script lang="ts">
  import type { PoolInsights } from '$lib/stores/pool';

  let { insights, loading }: { insights: PoolInsights | null; loading: boolean } = $props();
</script>

<div class="pool-insights">
  {#if loading}
    <div class="loading-state">
      <div class="spinner"></div>
      <p class="loading-text">Generating insights...</p>
    </div>
  {:else if insights}
    {#if insights.error}
      <div class="error-state">
        <p class="error-text">{insights.health}</p>
        <p class="error-subtext">{insights.patterns}</p>
      </div>
    {:else}
      <div class="insights-grid">
        <!-- Health Insight -->
        <div class="insight-section health">
          <div class="insight-header">
            <h4 class="insight-title">Health Assessment</h4>
            <div class="insight-indicator"></div>
          </div>
          <div class="insight-content">
            {insights.health}
          </div>
        </div>

        <!-- Pattern Insight -->
        <div class="insight-section patterns">
          <div class="insight-header">
            <h4 class="insight-title">Pattern Analysis</h4>
            <div class="insight-indicator"></div>
          </div>
          <div class="insight-content">
            {insights.patterns}
          </div>
        </div>

        <!-- Action Insight -->
        <div class="insight-section actions">
          <div class="insight-header">
            <h4 class="insight-title">Recommended Actions</h4>
            <div class="insight-indicator"></div>
          </div>
          <div class="insight-content">
            {insights.actions}
          </div>
        </div>
      </div>

      <div class="insight-footer">
        <span class="timestamp mono">
          {new Date(insights.generated_at).toLocaleString()}
        </span>
      </div>
    {/if}
  {:else}
    <div class="empty-state">
      <p class="empty-text">Generate insights to see personalized analysis</p>
    </div>
  {/if}
</div>

<style>
  .pool-insights {
    display: flex;
    flex-direction: column;
    gap: var(--space-6);
  }

  /* ═══ Loading / Empty / Error States ═══ */
  .loading-state,
  .empty-state,
  .error-state {
    padding: var(--space-12);
    text-align: center;
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-radius: 4px;
  }

  .loading-text,
  .empty-text {
    color: var(--text-muted);
    font-size: var(--text-sm);
  }

  .error-text {
    color: var(--glow-coral);
    font-size: var(--text-sm);
    margin-bottom: var(--space-2);
  }

  .error-subtext {
    color: var(--text-muted);
    font-size: var(--text-xs);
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

  /* ═══ Insights Grid ═══ */
  .insights-grid {
    display: grid;
    grid-template-columns: 1fr;
    gap: var(--space-4);
  }

  /* ═══ Insight Sections ═══ */
  .insight-section {
    position: relative;
    display: flex;
    flex-direction: column;
    gap: var(--space-4);
    padding: var(--space-6);
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-radius: 4px;
    transition: all var(--duration-normal) var(--ease-water);
  }

  .insight-section::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    width: 3px;
    height: 100%;
    background: var(--glow-cyan);
    opacity: 0;
    transition: opacity var(--duration-normal) var(--ease-water);
  }

  .insight-section:hover {
    background: var(--void-3);
    border-color: var(--border-visible);
  }

  .insight-section:hover::before {
    opacity: 0.5;
  }

  /* Section-specific accent colors */
  .insight-section.health::before {
    background: var(--glow-teal);
  }

  .insight-section.patterns::before {
    background: var(--glow-cyan);
  }

  .insight-section.actions::before {
    background: var(--glow-amber);
  }

  /* ═══ Insight Header ═══ */
  .insight-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-bottom: var(--space-3);
    border-bottom: 1px solid var(--border-subtle);
  }

  .insight-title {
    font-family: var(--font-mono);
    font-size: var(--text-xs);
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
    color: var(--text-muted);
  }

  .insight-indicator {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: var(--glow-cyan);
    opacity: 0.3;
  }

  .insight-section.health .insight-indicator {
    background: var(--glow-teal);
  }

  .insight-section.patterns .insight-indicator {
    background: var(--glow-cyan);
  }

  .insight-section.actions .insight-indicator {
    background: var(--glow-amber);
    opacity: 0.6;
  }

  /* ═══ Insight Content ═══ */
  .insight-content {
    font-size: var(--text-sm);
    line-height: var(--leading-relaxed);
    color: var(--text-secondary);
    white-space: pre-wrap;
    letter-spacing: var(--tracking-normal);
  }

  /* ═══ Footer ═══ */
  .insight-footer {
    padding-top: var(--space-4);
    border-top: 1px solid var(--border-subtle);
    text-align: right;
  }

  .timestamp {
    font-size: var(--text-xs);
    color: var(--text-ghost);
  }

  /* ═══ Responsive ═══ */
  @media (min-width: 900px) {
    .insights-grid {
      grid-template-columns: repeat(3, 1fr);
    }
  }
</style>
