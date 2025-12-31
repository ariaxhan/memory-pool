<script lang="ts">
  import type { MemoryMatter } from '$lib/stores/matter';

  let { data }: { data: MemoryMatter[] } = $props();

  const highValueEntries = $derived(
    data
      .filter(m => m.nutrient_density >= 4)
      .sort((a, b) => b.nutrient_density - a.nutrient_density)
      .slice(0, 10)
  );

  function truncate(text: string, length: number): string {
    return text.length > length ? text.substring(0, length) + '...' : text;
  }

  function formatDate(dateStr: string): string {
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
  }
</script>

<div class="memory-insights">
  {#if highValueEntries.length === 0}
    <div class="empty-message">
      <span class="empty-icon">◇</span>
      <p class="muted">No high-nutrient entries yet</p>
      <p class="hint">Entries with nutrient density ≥4 appear here</p>
    </div>
  {:else}
    <div class="insights-list">
      {#each highValueEntries as entry}
        <div class="insight-card">
          <div class="insight-header">
            <span class="insight-id">{entry.id}</span>
            <div class="insight-metrics">
              <span class="metric nutrient" title="Nutrient Density">
                N:{entry.nutrient_density}
              </span>
              <span class="metric toxicity" title="Toxicity">
                T:{entry.toxicity}
              </span>
            </div>
          </div>
          <p class="insight-content">{truncate(entry.raw, 120)}</p>
          <div class="insight-footer">
            <span class="insight-date">{formatDate(entry.timestamp_actual)}</span>
            <span class="insight-layers">{entry.layers.split('|').join(' · ')}</span>
          </div>
        </div>
      {/each}
    </div>
  {/if}
</div>

<style>
  .memory-insights {
    width: 100%;
    height: 100%;
    overflow-y: auto;
    padding: var(--space-2);
  }

  .empty-message {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    height: 100%;
    text-align: center;
    gap: var(--space-2);
  }

  .empty-icon {
    font-size: 32px;
    color: var(--text-ghost);
  }

  .hint {
    font-size: var(--text-xs);
    color: var(--text-ghost);
  }

  .insights-list {
    display: flex;
    flex-direction: column;
    gap: var(--space-3);
  }

  .insight-card {
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    padding: var(--space-3);
    transition: all var(--duration-fast) var(--ease-water);
  }

  .insight-card:hover {
    border-color: var(--glow-cyan);
    background: var(--surface-2);
  }

  .insight-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: var(--space-2);
  }

  .insight-id {
    font-family: var(--font-mono);
    font-size: var(--text-xs);
    color: var(--text-secondary);
    letter-spacing: var(--tracking-wide);
  }

  .insight-metrics {
    display: flex;
    gap: var(--space-2);
  }

  .metric {
    font-family: var(--font-mono);
    font-size: var(--text-xs);
    padding: 2px 6px;
    border-radius: var(--radius-sm);
    font-weight: 500;
  }

  .metric.nutrient {
    background: rgba(65, 181, 160, 0.2);
    color: var(--glow-cyan);
    border: 1px solid rgba(65, 181, 160, 0.3);
  }

  .metric.toxicity {
    background: rgba(230, 169, 89, 0.2);
    color: var(--glow-gold);
    border: 1px solid rgba(230, 169, 89, 0.3);
  }

  .insight-content {
    color: var(--text-primary);
    line-height: 1.5;
    margin-bottom: var(--space-2);
    font-size: var(--text-sm);
  }

  .insight-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: var(--text-xs);
    color: var(--text-secondary);
  }

  .insight-date {
    font-family: var(--font-mono);
  }

  .insight-layers {
    color: var(--text-ghost);
  }
</style>
