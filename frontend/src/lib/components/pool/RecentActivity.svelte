<script lang="ts">
  import type { MemoryMatter } from '$lib/stores/matter';
  import { formatRelativeDate, truncate, parseLayers } from '$lib/utils/format';

  let { items }: { items: MemoryMatter[] } = $props();
</script>

<div class="recent-activity">
  {#if items.length === 0}
    <div class="empty-state">
      <span class="empty-icon">○</span>
      <p>No recent matter</p>
      <span class="muted">The pool awaits...</span>
    </div>
  {:else}
    <ul class="activity-list">
      {#each items as item (item.id)}
        <li class="activity-item">
          <div class="item-header">
            <span class="item-id mono">{item.id}</span>
            <span class="item-date muted mono">{formatRelativeDate(item.timestamp_actual)}</span>
          </div>
          <p class="item-raw">{truncate(item.raw, 120)}</p>
          <div class="item-meta">
            <div class="layers">
              {#each parseLayers(item.layers) as layer}
                <span class="layer-tag">{layer}</span>
              {/each}
            </div>
            <div class="indicators">
              <span class="toxicity" title="Toxicity: {item.toxicity}">
                ☠ {item.toxicity}
              </span>
              <span class="nutrient" title="Nutrient: {item.nutrient_density}">
                ✦ {item.nutrient_density}
              </span>
            </div>
          </div>
        </li>
      {/each}
    </ul>
  {/if}
</div>

<style>
  .recent-activity {
    display: flex;
    flex-direction: column;
  }

  .empty-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: var(--space-8);
    text-align: center;
    color: var(--text-secondary);
  }

  .empty-icon {
    font-size: var(--text-2xl);
    color: var(--text-ghost);
    margin-bottom: var(--space-2);
  }

  .activity-list {
    list-style: none;
    display: flex;
    flex-direction: column;
    gap: var(--space-3);
  }

  .activity-item {
    padding: var(--space-4);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    transition: all var(--duration-normal) var(--ease-water);
  }

  .activity-item:hover {
    background: var(--surface-2);
    border-color: var(--border-visible);
  }

  .item-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: var(--space-2);
  }

  .item-id {
    font-size: var(--text-xs);
    color: var(--glow-cyan);
  }

  .item-date {
    font-size: var(--text-xs);
  }

  .item-raw {
    font-size: var(--text-sm);
    color: var(--text-primary);
    line-height: var(--leading-relaxed);
    margin-bottom: var(--space-3);
  }

  .item-meta {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: var(--space-2);
  }

  .layers {
    display: flex;
    gap: var(--space-1);
    flex-wrap: wrap;
  }

  .layer-tag {
    font-size: var(--text-xs);
    padding: var(--space-1) var(--space-2);
    background: var(--surface-2);
    border-radius: var(--radius-sm);
    color: var(--text-secondary);
  }

  .indicators {
    display: flex;
    gap: var(--space-3);
    font-size: var(--text-xs);
  }

  .toxicity {
    color: var(--glow-coral);
  }

  .nutrient {
    color: var(--glow-cyan);
  }
</style>
