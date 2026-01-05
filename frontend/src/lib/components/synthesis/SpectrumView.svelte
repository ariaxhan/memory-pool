<script lang="ts">
  import type { SynthesisOutput } from '$lib/stores/synthesis';
  import { getSynthesisIcon, getSynthesisColor } from '$lib/utils/format';

  let { syntheses }: { syntheses: SynthesisOutput[] } = $props();

  const types = ['medicine', 'fuel', 'material', 'toxin', 'unknown'];

  // Group and sort by type and concentration
  const spectrumData = $derived(() => {
    const grouped: Record<string, SynthesisOutput[]> = {};
    
    types.forEach(type => {
      grouped[type] = syntheses
        .filter(s => s.type === type)
        .sort((a, b) => b.concentration - a.concentration);
    });

    return grouped;
  });

  function getIntensityStyle(concentration: number): string {
    const opacity = 0.4 + (concentration / 5) * 0.6; // 0.4 to 1.0
    const scale = 0.85 + (concentration / 5) * 0.15; // 0.85 to 1.0
    return `opacity: ${opacity}; transform: scale(${scale});`;
  }
</script>

<div class="spectrum-view">
  {#each types as type}
    {@const items = spectrumData()[type]}
    {#if items.length > 0}
      <div class="spectrum-column" style="--type-color: {getSynthesisColor(type)}">
        <div class="column-header">
          <span class="type-icon">{getSynthesisIcon(type)}</span>
          <h3 class="type-name">{type}</h3>
          <span class="type-count">{items.length}</span>
        </div>

        <div class="spectrum-items">
          {#each items as synthesis}
            <div
              class="spectrum-card"
              style="{getIntensityStyle(synthesis.concentration)}"
              title="{synthesis.label} ({synthesis.concentration}/5)"
            >
              <div class="card-concentration">
                {#each Array(5) as _, i}
                  <span class="dot" class:filled={i < synthesis.concentration}></span>
                {/each}
              </div>
              <div class="card-label">{synthesis.label}</div>
              <div class="card-description">{synthesis.description}</div>
              <div class="card-footer">
                <span class="card-id mono">{synthesis.id}</span>
              </div>
            </div>
          {/each}
        </div>
      </div>
    {/if}
  {/each}
</div>

<style>
  .spectrum-view {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
    gap: var(--space-4);
    align-items: start;
  }

  .spectrum-column {
    display: flex;
    flex-direction: column;
    gap: var(--space-3);
  }

  .column-header {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    padding: var(--space-3) var(--space-4);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-left: 3px solid var(--type-color);
    border-radius: var(--radius-md);
    position: sticky;
    top: 0;
    z-index: 10;
  }

  .type-icon {
    font-size: var(--text-xl);
    color: var(--type-color);
    text-shadow: 0 0 8px var(--type-color);
  }

  .type-name {
    flex: 1;
    font-size: var(--text-base);
    font-weight: 600;
    color: var(--text-primary);
    text-transform: capitalize;
  }

  .type-count {
    font-size: var(--text-sm);
    font-weight: 600;
    color: var(--type-color);
    background: var(--surface-2);
    padding: var(--space-1) var(--space-2);
    border-radius: var(--radius-sm);
  }

  .spectrum-items {
    display: flex;
    flex-direction: column;
    gap: var(--space-2);
  }

  .spectrum-card {
    padding: var(--space-3);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-left: 2px solid var(--type-color);
    border-radius: var(--radius-md);
    transition: all var(--duration-normal) var(--ease-water);
    cursor: pointer;
  }

  .spectrum-card:hover {
    background: var(--surface-2);
    border-color: var(--type-color);
    transform: scale(1.02) !important;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
    opacity: 1 !important;
  }

  .card-concentration {
    display: flex;
    gap: 3px;
    margin-bottom: var(--space-2);
  }

  .dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: var(--surface-3);
    transition: background var(--duration-fast) var(--ease-water);
  }

  .dot.filled {
    background: var(--type-color);
    box-shadow: 0 0 4px var(--type-color);
  }

  .card-label {
    font-size: var(--text-sm);
    font-weight: 500;
    color: var(--text-primary);
    margin-bottom: var(--space-1);
    line-height: var(--leading-tight);
  }

  .card-description {
    font-size: var(--text-xs);
    color: var(--text-secondary);
    line-height: var(--leading-relaxed);
    margin-bottom: var(--space-2);
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }

  .card-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-top: var(--space-2);
    border-top: 1px solid var(--border-subtle);
  }

  .card-id {
    font-size: var(--text-xs);
    color: var(--text-muted);
  }

  /* Responsive adjustments */
  @media (max-width: 768px) {
    .spectrum-view {
      grid-template-columns: 1fr;
    }

    .column-header {
      position: relative;
    }
  }
</style>




