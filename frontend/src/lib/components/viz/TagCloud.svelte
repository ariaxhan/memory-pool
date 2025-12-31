<script lang="ts">
  import type { MemoryMatter } from '$lib/stores/matter';
  import { updateVizFilters } from '$lib/stores/vizFilters';

  let { data }: { data: MemoryMatter[] } = $props();

  let displayLimit = $state(30);

  interface TagData {
    tag: string;
    count: number;
    avgToxicity: number;
    avgNutrient: number;
    valence: number;
  }

  const fullTagData = $derived.by(() => {
    const tagStats: Record<string, {
      count: number;
      toxicitySum: number;
      nutrientSum: number;
    }> = {};

    data.forEach(item => {
      if (!item.tags) return;

      const tags = item.tags.split(',').map(t => t.trim()).filter(Boolean);
      tags.forEach(tag => {
        if (!tagStats[tag]) {
          tagStats[tag] = { count: 0, toxicitySum: 0, nutrientSum: 0 };
        }
        tagStats[tag].count++;
        tagStats[tag].toxicitySum += item.toxicity;
        tagStats[tag].nutrientSum += item.nutrient_density;
      });
    });

    return Object.entries(tagStats)
      .map(([tag, stats]) => ({
        tag,
        count: stats.count,
        avgToxicity: stats.toxicitySum / stats.count,
        avgNutrient: stats.nutrientSum / stats.count,
        valence: (stats.nutrientSum - stats.toxicitySum) / stats.count
      }))
      .sort((a, b) => b.count - a.count);
  });

  const tagData = $derived(fullTagData.slice(0, displayLimit));
  const maxCount = $derived(Math.max(...tagData.map(t => t.count)));

  function getTagSize(count: number): number {
    const minSize = 12;
    const maxSize = 32;
    const ratio = count / maxCount;
    return minSize + (maxSize - minSize) * ratio;
  }

  function getTagColor(valence: number): string {
    if (valence > 1.5) return '#41b5a0';
    if (valence > 0.5) return '#5ccfe6';
    if (valence > -0.5) return '#9d7cd8';
    if (valence > -1.5) return '#e6a959';
    return '#e65959';
  }

  function handleTagClick(tag: string) {
    updateVizFilters({ searchPattern: tag });
  }
</script>

<div class="tag-cloud">
  <div class="controls">
    <div class="limit-selector">
      <button
        class="limit-btn"
        class:active={displayLimit === 20}
        onclick={() => displayLimit = 20}
      >
        Top 20
      </button>
      <button
        class="limit-btn"
        class:active={displayLimit === 30}
        onclick={() => displayLimit = 30}
      >
        Top 30
      </button>
      <button
        class="limit-btn"
        class:active={displayLimit === 50}
        onclick={() => displayLimit = 50}
      >
        Top 50
      </button>
      <button
        class="limit-btn"
        class:active={displayLimit === 100}
        onclick={() => displayLimit = 100}
      >
        All
      </button>
    </div>
  </div>

  {#if tagData.length === 0}
    <div class="empty-message">
      <span class="empty-icon">◇</span>
      <p class="muted">No tags found</p>
    </div>
  {:else}
    <div class="cloud">
      {#each tagData as item}
        <button
          class="tag-item"
          style="
            font-size: {getTagSize(item.count)}px;
            color: {getTagColor(item.valence)};
          "
          title="Count: {item.count} | Avg T:{item.avgToxicity.toFixed(1)} N:{item.avgNutrient.toFixed(1)} | Valence: {item.valence > 0 ? '+' : ''}{item.valence.toFixed(1)}"
          onclick={() => handleTagClick(item.tag)}
        >
          {item.tag}
        </button>
      {/each}
    </div>

    <div class="legend">
      <div class="legend-item">
        <div class="legend-color" style="background: #41b5a0"></div>
        <span>Very Positive</span>
      </div>
      <div class="legend-item">
        <div class="legend-color" style="background: #5ccfe6"></div>
        <span>Positive</span>
      </div>
      <div class="legend-item">
        <div class="legend-color" style="background: #9d7cd8"></div>
        <span>Neutral</span>
      </div>
      <div class="legend-item">
        <div class="legend-color" style="background: #e6a959"></div>
        <span>Negative</span>
      </div>
      <div class="legend-item">
        <div class="legend-color" style="background: #e65959"></div>
        <span>Very Negative</span>
      </div>
    </div>
  {/if}
</div>

<style>
  .tag-cloud {
    width: 100%;
    max-width: 100%;
    height: 100%;
    padding: var(--space-3);
    display: flex;
    flex-direction: column;
    gap: var(--space-4);
    overflow-y: auto;
    overflow-x: hidden;
  }

  .controls {
    display: flex;
    justify-content: center;
    padding-bottom: var(--space-2);
    border-bottom: 1px solid var(--border-subtle);
  }

  .limit-selector {
    display: flex;
    gap: var(--space-1);
    background: var(--surface-2);
    padding: var(--space-1);
    border-radius: var(--radius-md);
  }

  .limit-btn {
    padding: var(--space-1) var(--space-3);
    background: transparent;
    border: 1px solid transparent;
    border-radius: var(--radius-sm);
    color: var(--text-secondary);
    font-size: var(--text-xs);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .limit-btn:hover {
    background: var(--surface-1);
    color: var(--text-primary);
  }

  .limit-btn.active {
    background: var(--glow-cyan);
    border-color: var(--glow-cyan);
    color: var(--void-0);
  }

  .empty-message {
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

  .cloud {
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    align-items: center;
    gap: var(--space-3);
    padding: var(--space-4);
    min-height: 200px;
  }

  .tag-item {
    background: none;
    border: none;
    padding: var(--space-1) var(--space-2);
    font-weight: 500;
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
    line-height: 1.4;
    border-radius: var(--radius-sm);
  }

  .tag-item:hover {
    transform: scale(1.1);
    background: rgba(255, 255, 255, 0.05);
  }

  .legend {
    display: flex;
    justify-content: center;
    gap: var(--space-4);
    padding-top: var(--space-3);
    border-top: 1px solid var(--border-subtle);
    flex-wrap: wrap;
  }

  .legend-item {
    display: flex;
    align-items: center;
    gap: var(--space-2);
  }

  .legend-color {
    width: 12px;
    height: 12px;
    border-radius: 2px;
  }

  .legend-item span {
    font-size: var(--text-xs);
    color: var(--text-secondary);
  }

  @media (max-width: 768px) {
    .cloud {
      gap: var(--space-2);
      padding: var(--space-2);
    }

    .legend {
      gap: var(--space-2);
    }
  }
</style>
