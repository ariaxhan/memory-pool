<script lang="ts">
  import type { SynthesisOutput } from '$lib/stores/synthesis';
  import { formatDate, getSynthesisIcon, getSynthesisColor } from '$lib/utils/format';

  let { output }: { output: SynthesisOutput } = $props();

  let isExpanded = $state(false);

  const icon = $derived(getSynthesisIcon(output.type));
  const color = $derived(getSynthesisColor(output.type));
  const sources = $derived(output.derived_from.split(',').map(s => s.trim()));
</script>

<article
  class="output-card"
  class:expanded={isExpanded}
  onclick={() => isExpanded = !isExpanded}
  style="--type-color: {color}"
>
  <div class="card-header">
    <span class="type-icon" title={output.type}>{icon}</span>
    <div class="header-content">
      <h3 class="output-label">{output.label}</h3>
      <span class="output-type">{output.type}</span>
    </div>
    <div class="concentration">
      {#each Array(5) as _, i}
        <span class="concentration-dot" class:filled={i < output.concentration}></span>
      {/each}
    </div>
  </div>

  <p class="output-description">{output.description}</p>

  {#if isExpanded}
    <div class="expanded-content animate-fade-in">
      <div class="detail-section">
        <h4>Application</h4>
        <p>{output.application}</p>
      </div>

      <div class="detail-section">
        <h4>Derived From</h4>
        <div class="source-list">
          {#each sources as source}
            <span class="source-chip mono">{source}</span>
          {/each}
        </div>
      </div>

      <div class="detail-section">
        <h4>Harvest Date</h4>
        <span class="mono">{formatDate(output.harvest_date)}</span>
      </div>
    </div>
  {/if}

  <div class="card-footer">
    <span class="output-id mono">{output.id}</span>
    <span class="harvest-date muted mono">{formatDate(output.harvest_date)}</span>
  </div>
</article>

<style>
  .output-card {
    padding: var(--space-4);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    cursor: pointer;
    transition: all var(--duration-normal) var(--ease-water);
    border-left: 3px solid var(--type-color);
  }

  .output-card:hover {
    background: var(--surface-2);
    border-color: var(--border-visible);
  }

  .output-card.expanded {
    background: var(--surface-2);
  }

  .card-header {
    display: flex;
    align-items: flex-start;
    gap: var(--space-3);
    margin-bottom: var(--space-3);
  }

  .type-icon {
    font-size: var(--text-xl);
    color: var(--type-color);
    text-shadow: var(--shadow-glow-sm) var(--type-color);
  }

  .header-content {
    flex: 1;
  }

  .output-label {
    font-size: var(--text-base);
    font-weight: 500;
    color: var(--text-primary);
    margin-bottom: var(--space-1);
  }

  .output-type {
    font-size: var(--text-xs);
    color: var(--type-color);
    text-transform: capitalize;
  }

  .concentration {
    display: flex;
    gap: 3px;
  }

  .concentration-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--surface-3);
    transition: background var(--duration-fast) var(--ease-water);
  }

  .concentration-dot.filled {
    background: var(--type-color);
    box-shadow: 0 0 4px var(--type-color);
  }

  .output-description {
    font-size: var(--text-sm);
    color: var(--text-secondary);
    line-height: var(--leading-relaxed);
    margin-bottom: var(--space-3);
  }

  .expanded-content {
    padding-top: var(--space-4);
    border-top: 1px solid var(--border-subtle);
    margin-bottom: var(--space-4);
  }

  .detail-section {
    margin-bottom: var(--space-4);
  }

  .detail-section:last-child {
    margin-bottom: 0;
  }

  .detail-section h4 {
    font-size: var(--text-xs);
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
    color: var(--text-muted);
    margin-bottom: var(--space-1);
  }

  .detail-section p,
  .detail-section span {
    font-size: var(--text-sm);
    color: var(--text-secondary);
  }

  .source-list {
    display: flex;
    gap: var(--space-2);
    flex-wrap: wrap;
  }

  .source-chip {
    font-size: var(--text-xs);
    padding: var(--space-1) var(--space-2);
    background: var(--surface-3);
    border-radius: var(--radius-sm);
    color: var(--glow-cyan);
  }

  .card-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-top: var(--space-3);
    border-top: 1px solid var(--border-subtle);
  }

  .output-id {
    font-size: var(--text-xs);
    color: var(--text-muted);
  }

  .harvest-date {
    font-size: var(--text-xs);
  }
</style>
