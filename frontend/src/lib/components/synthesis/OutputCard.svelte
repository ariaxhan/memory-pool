<script lang="ts">
  import type { SynthesisOutput } from '$lib/stores/synthesis';
  import { formatDate, getSynthesisIcon, getSynthesisColor } from '$lib/utils/format';
  import { extractKeywords } from '$lib/utils/textAnalysis';

  let { output, onRelatedClick }: { 
    output: SynthesisOutput;
    onRelatedClick?: (synthesis: SynthesisOutput) => void;
  } = $props();

  let isExpanded = $state(false);

  const icon = $derived(getSynthesisIcon(output.type));
  const color = $derived(getSynthesisColor(output.type));
  const sources = $derived(output.derived_from.split(/[,|]/).map(s => s.trim()));
  const sourceCount = $derived(sources.length);
  
  // Extract theme tags from label and description
  const themeTags = $derived(() => {
    const text = `${output.label} ${output.description}`.toLowerCase();
    return extractKeywords(text, 3);
  });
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
      <div class="header-meta">
        <span class="output-type">{output.type}</span>
        <span class="source-count" title="{sourceCount} source{sourceCount !== 1 ? 's' : ''}">
          ◆ {sourceCount}
        </span>
      </div>
    </div>
    <div class="concentration">
      {#each Array(5) as _, i}
        <span class="concentration-dot" class:filled={i < output.concentration}></span>
      {/each}
    </div>
  </div>

  <p class="output-description">{output.description}</p>

  <!-- Theme tags -->
  {#if themeTags().length > 0}
    <div class="theme-tags">
      {#each themeTags() as tag}
        <span class="theme-tag">{tag}</span>
      {/each}
    </div>
  {/if}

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

      {#if onRelatedClick}
        <div class="detail-actions">
          <button class="action-button" onclick={() => onRelatedClick?.(output)}>
            <span>◈</span>
            Show Related
          </button>
        </div>
      {/if}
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

  .header-meta {
    display: flex;
    align-items: center;
    gap: var(--space-2);
  }

  .output-type {
    font-size: var(--text-xs);
    color: var(--type-color);
    text-transform: capitalize;
  }

  .source-count {
    font-size: var(--text-xs);
    color: var(--text-muted);
    font-family: var(--font-mono);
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

  .theme-tags {
    display: flex;
    gap: var(--space-2);
    flex-wrap: wrap;
    margin-bottom: var(--space-3);
  }

  .theme-tag {
    font-size: var(--text-xs);
    padding: var(--space-1) var(--space-2);
    background: var(--surface-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    color: var(--text-muted);
    text-transform: lowercase;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .theme-tag:hover {
    background: var(--surface-3);
    color: var(--type-color);
    border-color: var(--type-color);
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

  .detail-actions {
    margin-top: var(--space-3);
    padding-top: var(--space-3);
    border-top: 1px solid var(--border-subtle);
  }

  .action-button {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    padding: var(--space-2) var(--space-3);
    background: var(--surface-3);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-secondary);
    font-size: var(--text-sm);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .action-button:hover {
    background: var(--surface-4);
    border-color: var(--type-color);
    color: var(--type-color);
  }
</style>
