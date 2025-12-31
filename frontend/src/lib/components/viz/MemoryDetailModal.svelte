<script lang="ts">
  import type { MemoryMatter } from '$lib/stores/matter';
  import { selectedMemoryId } from '$lib/stores/vizFilters';

  let { memory, onClose }: { memory: MemoryMatter | null; onClose: () => void } = $props();

  function formatDate(dateStr: string): string {
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-US', {
      weekday: 'long',
      year: 'numeric',
      month: 'long',
      day: 'numeric'
    });
  }

  function handleBackdropClick(e: MouseEvent) {
    if (e.target === e.currentTarget) {
      onClose();
    }
  }

  function handleKeydown(e: KeyboardEvent) {
    if (e.key === 'Escape') {
      onClose();
    }
  }
</script>

<svelte:window onkeydown={handleKeydown} />

{#if memory}
  <div class="modal-backdrop" onclick={handleBackdropClick}>
    <div class="modal-content surface animate-fade-in">
      <header class="modal-header">
        <div class="header-main">
          <span class="memory-id mono">{memory.id}</span>
          <span class="memory-date">{formatDate(memory.timestamp_actual)}</span>
        </div>
        <button class="close-button" onclick={onClose}>✕</button>
      </header>

      <div class="modal-body">
        <div class="memory-text">
          {memory.raw}
        </div>

        <div class="memory-meta">
          <div class="meta-grid">
            <div class="meta-item">
              <label>Source</label>
              <span class="value">{memory.source_type}</span>
            </div>

            <div class="meta-item">
              <label>Confidence</label>
              <span class="value">{memory.timestamp_confidence}</span>
            </div>

            <div class="meta-item">
              <label>Decay State</label>
              <span class="value decay-{memory.decay_state}">{memory.decay_state}</span>
            </div>

            <div class="meta-item">
              <label>Source Date</label>
              <span class="value mono">{memory.source_date}</span>
            </div>
          </div>

          <div class="metrics">
            <div class="metric-bar">
              <label>Toxicity</label>
              <div class="bar">
                <div class="bar-fill toxicity" style="width: {(memory.toxicity / 5) * 100}%"></div>
              </div>
              <span class="metric-value">{memory.toxicity}</span>
            </div>

            <div class="metric-bar">
              <label>Nutrient</label>
              <div class="bar">
                <div class="bar-fill nutrient" style="width: {(memory.nutrient_density / 5) * 100}%"></div>
              </div>
              <span class="metric-value">{memory.nutrient_density}</span>
            </div>
          </div>

          <div class="layers-section">
            <label>Layers</label>
            <div class="layers">
              {#each memory.layers.split('|') as layer}
                <span class="layer-tag">{layer}</span>
              {/each}
            </div>
          </div>

          {#if memory.tags}
            <div class="tags-section">
              <label>Tags</label>
              <div class="tags">
                {#each memory.tags.split(',') as tag}
                  <span class="tag">{tag.trim()}</span>
                {/each}
              </div>
            </div>
          {/if}

          {#if memory.pool_reaction}
            <div class="reaction-section">
              <label>Pool Reaction</label>
              <p class="reaction">{memory.pool_reaction}</p>
            </div>
          {/if}

          {#if memory.linked_matter}
            <div class="linked-section">
              <label>Linked Matter</label>
              <div class="linked-ids">
                {#each memory.linked_matter.split(',') as linkedId}
                  <span class="linked-id mono">{linkedId.trim()}</span>
                {/each}
              </div>
            </div>
          {/if}
        </div>
      </div>
    </div>
  </div>
{/if}

<style>
  .modal-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.8);
    backdrop-filter: blur(4px);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 1000;
    padding: var(--space-4);
  }

  .modal-content {
    max-width: 700px;
    width: 100%;
    max-height: 90vh;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    border: 1px solid var(--border-visible);
    border-radius: var(--radius-lg);
  }

  .modal-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    padding: var(--space-4);
    border-bottom: 1px solid var(--border-subtle);
  }

  .header-main {
    display: flex;
    flex-direction: column;
    gap: var(--space-1);
  }

  .memory-id {
    font-size: var(--text-xs);
    color: var(--text-secondary);
    letter-spacing: var(--tracking-wide);
  }

  .memory-date {
    font-size: var(--text-sm);
    color: var(--text-primary);
    font-weight: 500;
  }

  .close-button {
    width: 32px;
    height: 32px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    color: var(--text-secondary);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .close-button:hover {
    background: var(--surface-2);
    color: var(--text-primary);
  }

  .modal-body {
    padding: var(--space-4);
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    gap: var(--space-6);
  }

  .memory-text {
    font-size: var(--text-base);
    line-height: 1.7;
    color: var(--text-primary);
    white-space: pre-wrap;
  }

  .memory-meta {
    display: flex;
    flex-direction: column;
    gap: var(--space-4);
  }

  .meta-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: var(--space-3);
  }

  .meta-item {
    display: flex;
    flex-direction: column;
    gap: var(--space-1);
  }

  .meta-item label {
    font-size: var(--text-xs);
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
    color: var(--text-secondary);
  }

  .meta-item .value {
    font-size: var(--text-sm);
    color: var(--text-primary);
    text-transform: capitalize;
  }

  .value.decay-fresh {
    color: var(--glow-cyan);
  }

  .value.decay-composting {
    color: var(--glow-gold);
  }

  .value.decay-inert {
    color: var(--text-ghost);
  }

  .metrics {
    display: flex;
    flex-direction: column;
    gap: var(--space-3);
  }

  .metric-bar {
    display: grid;
    grid-template-columns: 80px 1fr 40px;
    align-items: center;
    gap: var(--space-3);
  }

  .metric-bar label {
    font-size: var(--text-xs);
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
    color: var(--text-secondary);
  }

  .bar {
    height: 8px;
    background: var(--surface-2);
    border-radius: var(--radius-sm);
    overflow: hidden;
  }

  .bar-fill {
    height: 100%;
    transition: width var(--duration-normal) var(--ease-water);
  }

  .bar-fill.toxicity {
    background: linear-gradient(90deg, var(--glow-gold), var(--glow-coral));
  }

  .bar-fill.nutrient {
    background: linear-gradient(90deg, var(--glow-teal), var(--glow-cyan));
  }

  .metric-value {
    font-family: var(--font-mono);
    font-size: var(--text-sm);
    color: var(--text-primary);
    text-align: right;
  }

  .layers-section,
  .tags-section,
  .reaction-section,
  .linked-section {
    display: flex;
    flex-direction: column;
    gap: var(--space-2);
  }

  .layers-section label,
  .tags-section label,
  .reaction-section label,
  .linked-section label {
    font-size: var(--text-xs);
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
    color: var(--text-secondary);
  }

  .layers,
  .tags,
  .linked-ids {
    display: flex;
    flex-wrap: wrap;
    gap: var(--space-2);
  }

  .layer-tag {
    padding: var(--space-1) var(--space-3);
    background: var(--surface-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    font-size: var(--text-xs);
    color: var(--text-primary);
    text-transform: capitalize;
  }

  .tag {
    padding: var(--space-1) var(--space-2);
    background: rgba(92, 207, 230, 0.1);
    border: 1px solid rgba(92, 207, 230, 0.3);
    border-radius: var(--radius-sm);
    font-size: var(--text-xs);
    color: var(--glow-cyan);
  }

  .linked-id {
    padding: var(--space-1) var(--space-2);
    background: var(--surface-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    font-size: var(--text-xs);
    color: var(--text-secondary);
  }

  .reaction {
    font-size: var(--text-sm);
    line-height: 1.6;
    color: var(--text-primary);
    font-style: italic;
    background: var(--surface-1);
    padding: var(--space-3);
    border-left: 3px solid var(--glow-violet);
    border-radius: var(--radius-sm);
  }

  @media (max-width: 768px) {
    .meta-grid {
      grid-template-columns: 1fr;
    }

    .metric-bar {
      grid-template-columns: 70px 1fr 30px;
    }
  }
</style>
