<script lang="ts">
  import type { SynthesisOutput } from '$lib/stores/synthesis';
  import type { SemanticCluster } from '$lib/utils/synthesisAnalytics';
  import { createSemanticClusters } from '$lib/utils/synthesisAnalytics';
  import { getSynthesisIcon, getSynthesisColor } from '$lib/utils/format';

  let { syntheses }: { syntheses: SynthesisOutput[] } = $props();

  const clusters = $derived(createSemanticClusters(syntheses));

  // Color palette for clusters
  const clusterColors = [
    'var(--glow-cyan)',
    'var(--glow-purple)',
    'var(--glow-teal)',
    'var(--glow-pink)',
    'var(--glow-amber)',
    'var(--glow-green)',
    'var(--glow-blue)',
    'var(--glow-orange)'
  ];

  function getClusterColor(index: number): string {
    return clusterColors[index % clusterColors.length];
  }
</script>

<div class="atlas-view">
  {#each clusters as cluster, index}
    <div class="cluster-region" style="--cluster-color: {getClusterColor(index)}">
      <div class="region-header">
        <h3 class="region-theme">{cluster.theme}</h3>
        <span class="region-count">{cluster.syntheses.length}</span>
      </div>

      <div class="region-grid">
        {#each cluster.syntheses as synthesis}
          <div
            class="atlas-card"
            style="--type-color: {getSynthesisColor(synthesis.type)}"
            title="{synthesis.label}"
          >
            <div class="card-header">
              <span class="type-icon">{getSynthesisIcon(synthesis.type)}</span>
              <div class="card-concentration">
                {#each Array(5) as _, i}
                  <span class="dot" class:filled={i < synthesis.concentration}></span>
                {/each}
              </div>
            </div>

            <div class="card-label">{synthesis.label}</div>
            <div class="card-type">{synthesis.type}</div>
            
            <div class="card-description">{synthesis.description}</div>

            <div class="card-footer">
              <span class="card-id mono">{synthesis.id}</span>
            </div>
          </div>
        {/each}
      </div>
    </div>
  {/each}
</div>

<style>
  .atlas-view {
    display: flex;
    flex-direction: column;
    gap: var(--space-6);
  }

  .cluster-region {
    padding: var(--space-5);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-left: 4px solid var(--cluster-color);
    border-radius: var(--radius-lg);
    transition: all var(--duration-normal) var(--ease-water);
  }

  .cluster-region:hover {
    background: var(--surface-2);
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
  }

  .region-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: var(--space-4);
    padding-bottom: var(--space-3);
    border-bottom: 1px solid var(--border-subtle);
  }

  .region-theme {
    font-size: var(--text-xl);
    font-weight: 600;
    color: var(--cluster-color);
    text-transform: capitalize;
    text-shadow: 0 0 12px var(--cluster-color);
  }

  .region-count {
    font-size: var(--text-base);
    font-weight: 600;
    color: var(--cluster-color);
    background: var(--surface-2);
    padding: var(--space-2) var(--space-3);
    border-radius: var(--radius-md);
  }

  .region-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
    gap: var(--space-3);
  }

  .atlas-card {
    padding: var(--space-3);
    background: var(--surface-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    transition: all var(--duration-normal) var(--ease-water);
    cursor: pointer;
  }

  .atlas-card:hover {
    background: var(--surface-3);
    border-color: var(--type-color);
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
  }

  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: var(--space-2);
  }

  .type-icon {
    font-size: var(--text-lg);
    color: var(--type-color);
    text-shadow: 0 0 6px var(--type-color);
  }

  .card-concentration {
    display: flex;
    gap: 3px;
  }

  .dot {
    width: 5px;
    height: 5px;
    border-radius: 50%;
    background: var(--surface-3);
  }

  .dot.filled {
    background: var(--type-color);
    box-shadow: 0 0 3px var(--type-color);
  }

  .card-label {
    font-size: var(--text-sm);
    font-weight: 500;
    color: var(--text-primary);
    margin-bottom: var(--space-1);
    line-height: var(--leading-tight);
  }

  .card-type {
    font-size: var(--text-xs);
    color: var(--type-color);
    text-transform: capitalize;
    margin-bottom: var(--space-2);
  }

  .card-description {
    font-size: var(--text-xs);
    color: var(--text-secondary);
    line-height: var(--leading-relaxed);
    margin-bottom: var(--space-2);
    display: -webkit-box;
    -webkit-line-clamp: 3;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }

  .card-footer {
    padding-top: var(--space-2);
    border-top: 1px solid var(--border-subtle);
  }

  .card-id {
    font-size: var(--text-xs);
    color: var(--text-muted);
  }

  /* Responsive adjustments */
  @media (max-width: 768px) {
    .region-grid {
      grid-template-columns: 1fr;
    }
  }
</style>




