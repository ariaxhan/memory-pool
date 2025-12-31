<script lang="ts">
  import type { MemoryMatter } from '$lib/stores/matter';

  let { data, onMemoryClick }: {
    data: MemoryMatter[];
    onMemoryClick?: (id: string) => void;
  } = $props();

  let displayMode = $state<'all' | 'peaks'>('all');
  let displayLimit = $state(20);

  const sortedData = $derived.by(() => {
    let filtered = [...data];

    if (displayMode === 'peaks') {
      filtered = filtered.filter(d => d.toxicity >= 3 || d.nutrient_density >= 3);
    }

    return filtered
      .sort((a, b) => new Date(b.timestamp_actual).getTime() - new Date(a.timestamp_actual).getTime())
      .slice(0, displayLimit);
  });

  function formatDate(dateStr: string): string {
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
  }

  function truncate(text: string, length: number): string {
    return text.length > length ? text.substring(0, length) + '...' : text;
  }

  function getValenceColor(toxicity: number, nutrient: number): string {
    const valence = nutrient - toxicity;
    if (valence > 1) return 'var(--glow-teal)';
    if (valence > 0) return 'var(--glow-cyan)';
    if (valence > -1) return 'var(--glow-amber)';
    return 'var(--glow-coral)';
  }
</script>

<div class="memory-timeline">
  <div class="controls">
    <div class="mode-selector">
      <button
        class="mode-btn"
        class:active={displayMode === 'all'}
        onclick={() => displayMode = 'all'}
      >
        All
      </button>
      <button
        class="mode-btn"
        class:active={displayMode === 'peaks'}
        onclick={() => displayMode = 'peaks'}
      >
        Peaks
      </button>
    </div>

    <div class="limit-selector">
      <button class="limit-btn" class:active={displayLimit === 10} onclick={() => displayLimit = 10}>10</button>
      <button class="limit-btn" class:active={displayLimit === 20} onclick={() => displayLimit = 20}>20</button>
      <button class="limit-btn" class:active={displayLimit === 50} onclick={() => displayLimit = 50}>50</button>
    </div>
  </div>

  {#if sortedData.length === 0}
    <div class="empty-state">
      <span class="empty-icon">-</span>
      <p class="muted">No memories match criteria</p>
    </div>
  {:else}
    <div class="timeline">
      {#each sortedData as memory, i}
        <button
          class="timeline-item"
          onclick={() => onMemoryClick && onMemoryClick(memory.id)}
        >
          <div class="timeline-marker">
            <div class="marker-dot" style="background: {getValenceColor(memory.toxicity, memory.nutrient_density)}"></div>
            {#if i < sortedData.length - 1}
              <div class="marker-line"></div>
            {/if}
          </div>

          <div class="timeline-content">
            <div class="content-header">
              <span class="memory-id mono">{memory.id}</span>
              <span class="memory-date">{formatDate(memory.timestamp_actual)}</span>
            </div>

            <p class="memory-text">{truncate(memory.raw, 120)}</p>

            <div class="content-footer">
              <div class="metrics">
                <span class="metric toxicity">T:{memory.toxicity}</span>
                <span class="metric nutrient">N:{memory.nutrient_density}</span>
              </div>
              <div class="layers">
                {#each memory.layers.split('|').slice(0, 2) as layer}
                  <span class="layer-tag">{layer}</span>
                {/each}
              </div>
            </div>
          </div>
        </button>
      {/each}
    </div>

    {#if sortedData.length < data.length}
      <div class="show-more">
        <span class="hint">Showing {sortedData.length} of {data.length}</span>
      </div>
    {/if}
  {/if}
</div>

<style>
  .memory-timeline {
    width: 100%;
    max-width: 100%;
    height: 100%;
    padding: var(--space-4);
    overflow-y: auto;
    overflow-x: hidden;
    display: flex;
    flex-direction: column;
    gap: var(--space-4);
    background: var(--void-1);
  }

  .controls {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-bottom: var(--space-3);
    border-bottom: 1px solid var(--border-subtle);
    gap: var(--space-2);
    flex-wrap: wrap;
  }

  .mode-selector,
  .limit-selector {
    display: flex;
    gap: var(--space-1);
    background: var(--surface-1);
    padding: var(--space-1);
    border-radius: var(--radius-sm);
  }

  .mode-btn,
  .limit-btn {
    padding: var(--space-1) var(--space-2);
    background: transparent;
    border: none;
    border-radius: var(--radius-sm);
    color: var(--text-secondary);
    font-size: var(--text-xs);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .mode-btn:hover,
  .limit-btn:hover {
    color: var(--text-primary);
    background: var(--surface-2);
  }

  .mode-btn.active,
  .limit-btn.active {
    background: var(--glow-cyan);
    color: var(--void-0);
  }

  .empty-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: var(--space-8);
    gap: var(--space-2);
  }

  .empty-icon {
    font-size: 32px;
    color: var(--text-ghost);
  }

  .timeline {
    display: flex;
    flex-direction: column;
  }

  .timeline-item {
    display: flex;
    gap: var(--space-3);
    padding: 0;
    background: none;
    border: none;
    text-align: left;
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .timeline-item:hover .timeline-content {
    background: var(--surface-2);
    border-color: var(--glow-cyan);
  }

  .timeline-marker {
    display: flex;
    flex-direction: column;
    align-items: center;
    width: 20px;
    flex-shrink: 0;
  }

  .marker-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    border: 2px solid var(--void-2);
    flex-shrink: 0;
  }

  .marker-line {
    width: 2px;
    flex: 1;
    background: var(--border-subtle);
    min-height: 20px;
  }

  .timeline-content {
    flex: 1;
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    padding: var(--space-3);
    margin-bottom: var(--space-2);
    transition: all var(--duration-fast) var(--ease-water);
  }

  .content-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: var(--space-2);
  }

  .memory-id {
    font-size: var(--text-xs);
    color: var(--text-secondary);
    letter-spacing: var(--tracking-wide);
  }

  .memory-date {
    font-size: var(--text-xs);
    color: var(--text-ghost);
  }

  .memory-text {
    color: var(--text-primary);
    font-size: var(--text-sm);
    line-height: 1.5;
    margin-bottom: var(--space-2);
  }

  .content-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: var(--space-2);
  }

  .metrics {
    display: flex;
    gap: var(--space-2);
  }

  .metric {
    font-family: var(--font-mono);
    font-size: var(--text-xs);
    padding: 2px 6px;
    border-radius: var(--radius-sm);
  }

  .metric.toxicity {
    background: rgba(230, 169, 89, 0.15);
    color: var(--glow-amber);
  }

  .metric.nutrient {
    background: rgba(65, 181, 160, 0.15);
    color: var(--glow-teal);
  }

  .layers {
    display: flex;
    gap: var(--space-1);
  }

  .layer-tag {
    font-size: var(--text-xs);
    color: var(--text-ghost);
    text-transform: capitalize;
  }

  .show-more {
    text-align: center;
    padding-top: var(--space-3);
    border-top: 1px solid var(--border-subtle);
  }

  .hint {
    font-size: var(--text-xs);
    color: var(--text-ghost);
  }
</style>
