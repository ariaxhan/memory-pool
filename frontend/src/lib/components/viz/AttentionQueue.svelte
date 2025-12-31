<script lang="ts">
  import type { MemoryMatter } from '$lib/stores/matter';

  let { data }: { data: MemoryMatter[] } = $props();

  const highToxicityEntries = $derived(
    data
      .filter(m => m.toxicity >= 4)
      .sort((a, b) => b.toxicity - a.toxicity)
      .slice(0, 10)
  );

  function truncate(text: string, length: number): string {
    return text.length > length ? text.substring(0, length) + '...' : text;
  }

  function formatDate(dateStr: string): string {
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
  }

  function getToxicityLabel(level: number): string {
    if (level === 5) return 'Critical';
    if (level === 4) return 'High';
    return 'Moderate';
  }
</script>

<div class="attention-queue">
  {#if highToxicityEntries.length === 0}
    <div class="empty-message">
      <span class="empty-icon">✓</span>
      <p class="muted">No high-toxicity entries</p>
      <p class="hint">Entries with toxicity ≥4 appear here</p>
    </div>
  {:else}
    <div class="queue-list">
      {#each highToxicityEntries as entry}
        <div class="queue-card" data-toxicity={entry.toxicity}>
          <div class="queue-header">
            <span class="queue-id">{entry.id}</span>
            <div class="queue-metrics">
              <span class="metric toxicity" title="Toxicity">
                {getToxicityLabel(entry.toxicity)}
              </span>
              <span class="metric nutrient" title="Nutrient Density">
                N:{entry.nutrient_density}
              </span>
            </div>
          </div>
          <p class="queue-content">{truncate(entry.raw, 120)}</p>
          <div class="queue-footer">
            <span class="queue-date">{formatDate(entry.timestamp_actual)}</span>
            <span class="queue-decay">{entry.decay_state}</span>
          </div>
        </div>
      {/each}
    </div>
  {/if}
</div>

<style>
  .attention-queue {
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
    color: var(--glow-cyan);
  }

  .hint {
    font-size: var(--text-xs);
    color: var(--text-ghost);
  }

  .queue-list {
    display: flex;
    flex-direction: column;
    gap: var(--space-3);
  }

  .queue-card {
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    padding: var(--space-3);
    transition: all var(--duration-fast) var(--ease-water);
  }

  .queue-card[data-toxicity="5"] {
    border-color: rgba(230, 89, 89, 0.5);
  }

  .queue-card:hover {
    border-color: var(--glow-gold);
    background: var(--surface-2);
  }

  .queue-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: var(--space-2);
  }

  .queue-id {
    font-family: var(--font-mono);
    font-size: var(--text-xs);
    color: var(--text-secondary);
    letter-spacing: var(--tracking-wide);
  }

  .queue-metrics {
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

  .metric.toxicity {
    background: rgba(230, 89, 89, 0.2);
    color: #e65959;
    border: 1px solid rgba(230, 89, 89, 0.3);
  }

  .metric.nutrient {
    background: rgba(65, 181, 160, 0.2);
    color: var(--glow-cyan);
    border: 1px solid rgba(65, 181, 160, 0.3);
  }

  .queue-content {
    color: var(--text-primary);
    line-height: 1.5;
    margin-bottom: var(--space-2);
    font-size: var(--text-sm);
  }

  .queue-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: var(--text-xs);
    color: var(--text-secondary);
  }

  .queue-date {
    font-family: var(--font-mono);
  }

  .queue-decay {
    color: var(--text-ghost);
    text-transform: lowercase;
  }
</style>
