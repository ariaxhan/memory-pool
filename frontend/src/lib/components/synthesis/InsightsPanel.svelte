<script lang="ts">
  import type { SynthesisStats } from '$lib/utils/synthesisAnalytics';

  let { stats, onFilterBySource }: {
    stats: SynthesisStats;
    onFilterBySource?: (sourceId: string) => void;
  } = $props();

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
</script>

<div class="insights-panel">
  <!-- Priority Alerts - Only show if there's something important -->
  {#if stats.dangerZones.length > 0 || stats.medicineCabinet.length > 0}
    <div class="alerts-row">
      {#if stats.dangerZones.length > 0}
        <div class="alert-card danger">
          <div class="alert-header">
            <span class="alert-icon">◇</span>
            <span class="alert-title">Toxins</span>
            <span class="alert-count">{stats.dangerZones.length}</span>
          </div>
          <div class="alert-items">
            {#each stats.dangerZones.slice(0, 3) as toxin (toxin.id)}
              <div class="alert-item">
                <span class="item-name">{toxin.label}</span>
                <span class="item-concentration">{toxin.concentration}/5</span>
              </div>
            {/each}
          </div>
        </div>
      {/if}

      {#if stats.medicineCabinet.length > 0}
        <div class="alert-card medicine">
          <div class="alert-header">
            <span class="alert-icon">✦</span>
            <span class="alert-title">Medicine</span>
            <span class="alert-count">{stats.medicineCabinet.length}</span>
          </div>
          <div class="alert-items">
            {#each stats.medicineCabinet.slice(0, 3) as med (med.id)}
              <div class="alert-item">
                <span class="item-name">{med.label}</span>
                <span class="item-concentration">{med.concentration}/5</span>
              </div>
            {/each}
          </div>
        </div>
      {/if}

      <!-- Top Sources -->
      {#if stats.sourceFertility.length > 0}
        <div class="alert-card sources">
          <div class="alert-header">
            <span class="alert-icon">◆</span>
            <span class="alert-title">Fertile Sources</span>
          </div>
          <div class="source-items">
            {#each stats.sourceFertility.slice(0, 4) as source (source.sourceId)}
              <button
                class="source-item"
                onclick={() => onFilterBySource?.(source.sourceId)}
              >
                <span class="source-id">{source.sourceId}</span>
                <span class="source-count">{source.count}</span>
              </button>
            {/each}
          </div>
        </div>
      {/if}
    </div>
  {/if}

  <!-- Pattern Echoes - Recurring themes -->
  {#if stats.patternEchoes.length > 0}
    <div class="patterns-row">
      <span class="patterns-label">Recurring themes:</span>
      <div class="pattern-chips">
        {#each stats.patternEchoes.slice(0, 8) as echo (echo.keyword)}
          <span class="pattern-chip">
            {echo.keyword}
            <span class="chip-count">{echo.count}</span>
          </span>
        {/each}
      </div>
    </div>
  {/if}
</div>

<style>
  .insights-panel {
    margin-bottom: var(--space-6);
  }

  .alerts-row {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: var(--space-3);
    margin-bottom: var(--space-4);
  }

  .alert-card {
    background: var(--void-2);
    border: 1px solid var(--void-4);
    border-radius: var(--radius-md);
    padding: var(--space-3);
  }

  .alert-card.danger {
    border-left: 3px solid var(--glow-coral);
  }

  .alert-card.medicine {
    border-left: 3px solid var(--glow-teal);
  }

  .alert-card.sources {
    border-left: 3px solid var(--glow-violet);
  }

  .alert-header {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    margin-bottom: var(--space-2);
    padding-bottom: var(--space-2);
    border-bottom: 1px solid var(--void-4);
  }

  .alert-icon {
    font-size: var(--text-base);
  }

  .danger .alert-icon {
    color: var(--glow-coral);
  }

  .medicine .alert-icon {
    color: var(--glow-teal);
  }

  .sources .alert-icon {
    color: var(--glow-violet);
  }

  .alert-title {
    font-size: var(--text-sm);
    font-weight: 500;
    color: var(--text-primary);
    flex: 1;
  }

  .alert-count {
    font-size: var(--text-xs);
    font-family: var(--font-mono);
    padding: 2px 6px;
    border-radius: var(--radius-sm);
    background: var(--void-4);
    color: var(--text-secondary);
  }

  .alert-items {
    display: flex;
    flex-direction: column;
    gap: var(--space-1);
  }

  .alert-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: var(--space-1) var(--space-2);
    background: var(--void-3);
    border-radius: var(--radius-sm);
  }

  .item-name {
    font-size: var(--text-xs);
    color: var(--text-primary);
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    flex: 1;
    margin-right: var(--space-2);
  }

  .item-concentration {
    font-size: var(--text-xs);
    font-family: var(--font-mono);
    font-weight: 600;
    padding: 2px 4px;
    border-radius: var(--radius-sm);
  }

  .danger .item-concentration {
    background: var(--glow-coral);
    color: var(--void-0);
  }

  .medicine .item-concentration {
    background: var(--glow-teal);
    color: var(--void-0);
  }

  .source-items {
    display: flex;
    flex-wrap: wrap;
    gap: var(--space-1);
  }

  .source-item {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    padding: var(--space-1) var(--space-2);
    background: var(--void-3);
    border: 1px solid var(--void-4);
    border-radius: var(--radius-sm);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .source-item:hover {
    background: var(--void-4);
    border-color: var(--glow-violet);
  }

  .source-id {
    font-size: var(--text-xs);
    font-family: var(--font-mono);
    color: var(--glow-violet);
  }

  .source-count {
    font-size: var(--text-xs);
    font-family: var(--font-mono);
    color: var(--text-muted);
  }

  .patterns-row {
    display: flex;
    align-items: center;
    gap: var(--space-3);
    flex-wrap: wrap;
  }

  .patterns-label {
    font-size: var(--text-xs);
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 0.05em;
  }

  .pattern-chips {
    display: flex;
    flex-wrap: wrap;
    gap: var(--space-2);
  }

  .pattern-chip {
    display: inline-flex;
    align-items: center;
    gap: var(--space-1);
    padding: var(--space-1) var(--space-2);
    background: var(--void-3);
    border: 1px solid var(--void-4);
    border-radius: var(--radius-md);
    font-size: var(--text-xs);
    color: var(--text-secondary);
    text-transform: capitalize;
  }

  .chip-count {
    font-family: var(--font-mono);
    font-size: 10px;
    padding: 1px 4px;
    background: var(--void-4);
    border-radius: var(--radius-sm);
    color: var(--glow-cyan);
  }

  @media (max-width: 768px) {
    .alerts-row {
      grid-template-columns: 1fr;
    }

    .patterns-row {
      flex-direction: column;
      align-items: flex-start;
    }
  }
</style>
