<script lang="ts">
  import type { SynthesisOutput } from '$lib/stores/synthesis';
  import { formatDate } from '$lib/utils/format';
  import { extractKeywords } from '$lib/utils/textAnalysis';

  let { output, onRelatedClick }: {
    output: SynthesisOutput;
    onRelatedClick?: (synthesis: SynthesisOutput) => void;
  } = $props();

  let isExpanded = $state(false);

  function getTypeIcon(type: string): string {
    const icons: Record<string, string> = {
      medicine: '✦',
      material: '◆',
      fuel: '◈',
      toxin: '◇',
      unknown: '○'
    };
    return icons[type] || '○';
  }

  function getTypeColor(type: string): string {
    const colors: Record<string, string> = {
      medicine: 'var(--glow-teal)',
      material: 'var(--glow-blue)',
      fuel: 'var(--glow-amber)',
      toxin: 'var(--glow-coral)',
      unknown: 'var(--text-muted)'
    };
    return colors[type] || 'var(--text-muted)';
  }

  const icon = $derived(getTypeIcon(output.type));
  const color = $derived(getTypeColor(output.type));
  const sources = $derived(output.derived_from.split(/[,|]/).map(s => s.trim()));
  const sourceCount = $derived(sources.length);
</script>

<article
  class="output-card"
  class:expanded={isExpanded}
  onclick={() => isExpanded = !isExpanded}
  onkeydown={(e) => e.key === 'Enter' && (isExpanded = !isExpanded)}
  role="button"
  tabindex="0"
  style="--type-color: {color}"
>
  <div class="card-header">
    <span class="type-icon">{icon}</span>
    <div class="header-content">
      <h3 class="output-label">{output.label}</h3>
      <div class="header-meta">
        <span class="output-type">{output.type}</span>
        <span class="source-count">{sourceCount} source{sourceCount !== 1 ? 's' : ''}</span>
      </div>
    </div>
    <div class="concentration">
      {#each Array(5) as _, i (i)}
        <span class="dot" class:filled={i < output.concentration}></span>
      {/each}
    </div>
  </div>

  <p class="output-description">{output.description}</p>

  {#if isExpanded}
    <div class="expanded-content">
      <div class="detail-section">
        <h4>Application</h4>
        <p>{output.application}</p>
      </div>

      <div class="detail-section">
        <h4>Sources</h4>
        <div class="source-list">
          {#each sources as source (source)}
            <span class="source-chip">{source}</span>
          {/each}
        </div>
      </div>

      {#if onRelatedClick}
        <button class="related-btn" onclick={(e) => { e.stopPropagation(); onRelatedClick?.(output); }}>
          Show Related
        </button>
      {/if}
    </div>
  {/if}

  <div class="card-footer">
    <span class="output-id">{output.id}</span>
    <span class="harvest-date">{formatDate(output.harvest_date)}</span>
  </div>
</article>

<style>
  .output-card {
    padding: var(--space-4);
    background: var(--void-2);
    border: 1px solid var(--void-4);
    border-radius: var(--radius-md);
    border-left: 3px solid var(--type-color);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .output-card:hover {
    background: var(--void-3);
    border-color: var(--void-5);
  }

  .output-card.expanded {
    background: var(--void-3);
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
    text-shadow: 0 0 8px var(--type-color);
  }

  .header-content {
    flex: 1;
    min-width: 0;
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

  .dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--void-4);
    transition: all var(--duration-fast) var(--ease-water);
  }

  .dot.filled {
    background: var(--type-color);
    box-shadow: 0 0 6px var(--type-color);
  }

  .output-description {
    font-size: var(--text-sm);
    color: var(--text-secondary);
    line-height: var(--leading-relaxed);
    margin-bottom: var(--space-3);
  }

  .expanded-content {
    padding-top: var(--space-3);
    border-top: 1px solid var(--void-4);
    margin-bottom: var(--space-3);
  }

  .detail-section {
    margin-bottom: var(--space-3);
  }

  .detail-section:last-child {
    margin-bottom: 0;
  }

  .detail-section h4 {
    font-size: var(--text-xs);
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--text-muted);
    margin-bottom: var(--space-1);
  }

  .detail-section p {
    font-size: var(--text-sm);
    color: var(--text-secondary);
    line-height: var(--leading-relaxed);
  }

  .source-list {
    display: flex;
    gap: var(--space-2);
    flex-wrap: wrap;
  }

  .source-chip {
    font-size: var(--text-xs);
    font-family: var(--font-mono);
    padding: var(--space-1) var(--space-2);
    background: var(--void-4);
    border-radius: var(--radius-sm);
    color: var(--glow-cyan);
  }

  .related-btn {
    margin-top: var(--space-3);
    padding: var(--space-2) var(--space-3);
    background: var(--void-4);
    border: 1px solid var(--void-5);
    border-radius: var(--radius-md);
    color: var(--text-secondary);
    font-size: var(--text-sm);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .related-btn:hover {
    background: var(--void-5);
    border-color: var(--type-color);
    color: var(--type-color);
  }

  .card-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-top: var(--space-3);
    border-top: 1px solid var(--void-4);
  }

  .output-id {
    font-size: var(--text-xs);
    font-family: var(--font-mono);
    color: var(--text-muted);
  }

  .harvest-date {
    font-size: var(--text-xs);
    font-family: var(--font-mono);
    color: var(--text-muted);
  }
</style>
