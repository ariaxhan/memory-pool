<script lang="ts">
  import type { MemoryMatter } from '$lib/stores/matter';
  import { toggleMatterSelection, selectedMatterIds } from '$lib/stores/matter';
  import { formatRelativeDate, truncate, parseLayers, parseTags, getLayerColor } from '$lib/utils/format';

  let {
    item,
    isSelected = false,
    onClick
  }: {
    item: MemoryMatter;
    isSelected?: boolean;
    onClick: () => void;
  } = $props();

  const layers = $derived(parseLayers(item.layers));
  const tags = $derived(parseTags(item.tags));
  const isChecked = $derived($selectedMatterIds.includes(item.id));

  function handleCheckbox(e: Event) {
    e.stopPropagation();
    toggleMatterSelection(item.id);
  }
</script>

<article
  class="matter-card"
  class:selected={isSelected}
  class:high-toxicity={item.toxicity >= 4}
  class:high-nutrient={item.nutrient_density >= 4}
  onclick={onClick}
  role="button"
  tabindex="0"
>
  <div class="card-header">
    <label class="checkbox-wrapper" onclick={(e) => e.stopPropagation()}>
      <input
        type="checkbox"
        checked={isChecked}
        onchange={handleCheckbox}
      />
      <span class="checkbox-custom"></span>
    </label>

    <span class="matter-id mono">{item.id}</span>
    <span class="matter-date mono muted">{formatRelativeDate(item.timestamp_actual)}</span>
  </div>

  {#if item.name}
    <h3 class="matter-name">{item.name}</h3>
  {/if}

  <p class="matter-raw">{truncate(item.raw, 150)}</p>

  <div class="card-footer">
    <div class="layers">
      {#each layers.slice(0, 3) as layer}
        <span
          class="layer-tag"
          style="--layer-color: {getLayerColor(layer)}"
        >
          {layer}
        </span>
      {/each}
      {#if layers.length > 3}
        <span class="layer-more">+{layers.length - 3}</span>
      {/if}
    </div>

    <div class="indicators">
      <span
        class="indicator toxicity"
        style="--level: {item.toxicity}"
        title="Toxicity: {item.toxicity}/5"
      >
        <span class="indicator-bar"></span>
      </span>
      <span
        class="indicator nutrient"
        style="--level: {item.nutrient_density}"
        title="Nutrient: {item.nutrient_density}/5"
      >
        <span class="indicator-bar"></span>
      </span>
    </div>
  </div>

  {#if tags.length > 0}
    <div class="tags">
      {#each tags.slice(0, 4) as tag}
        <span class="tag">{tag}</span>
      {/each}
      {#if tags.length > 4}
        <span class="tag-more">+{tags.length - 4}</span>
      {/if}
    </div>
  {/if}
</article>

<style>
  .matter-card {
    padding: var(--space-4);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    cursor: pointer;
    transition: all var(--duration-normal) var(--ease-water);
  }

  .matter-card:hover {
    background: var(--surface-2);
    border-color: var(--border-visible);
  }

  .matter-card.selected {
    background: var(--surface-2);
    border-color: var(--glow-cyan);
    box-shadow: var(--shadow-glow-sm) var(--glow-cyan);
  }

  .matter-card.high-toxicity {
    border-left: 3px solid var(--glow-coral);
  }

  .matter-card.high-nutrient:not(.high-toxicity) {
    border-left: 3px solid var(--glow-cyan);
  }

  .card-header {
    display: flex;
    align-items: center;
    gap: var(--space-3);
    margin-bottom: var(--space-2);
  }

  .checkbox-wrapper {
    position: relative;
    width: 18px;
    height: 18px;
    cursor: pointer;
  }

  .checkbox-wrapper input {
    position: absolute;
    opacity: 0;
    width: 100%;
    height: 100%;
    cursor: pointer;
  }

  .checkbox-custom {
    position: absolute;
    inset: 0;
    background: var(--surface-1);
    border: 1px solid var(--border-visible);
    border-radius: var(--radius-sm);
    transition: all var(--duration-fast) var(--ease-water);
  }

  .checkbox-wrapper input:checked + .checkbox-custom {
    background: var(--glow-cyan);
    border-color: var(--glow-cyan);
  }

  .checkbox-wrapper input:checked + .checkbox-custom::after {
    content: '✓';
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    font-size: 12px;
    color: var(--void-0);
  }

  .matter-id {
    font-size: var(--text-xs);
    color: var(--glow-cyan);
  }

  .matter-date {
    font-size: var(--text-xs);
    margin-left: auto;
  }

  .matter-name {
    font-size: var(--text-sm);
    font-weight: 500;
    color: var(--glow-amber);
    margin: var(--space-1) 0;
    font-style: italic;
  }

  .matter-raw {
    font-size: var(--text-sm);
    color: var(--text-primary);
    line-height: var(--leading-relaxed);
    margin-bottom: var(--space-3);
  }

  .card-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: var(--space-3);
  }

  .layers {
    display: flex;
    gap: var(--space-1);
    flex-wrap: wrap;
  }

  .layer-tag {
    font-size: 10px;
    padding: 2px 6px;
    background: color-mix(in srgb, var(--layer-color) 15%, transparent);
    border: 1px solid color-mix(in srgb, var(--layer-color) 30%, transparent);
    border-radius: var(--radius-sm);
    color: var(--layer-color);
    text-transform: capitalize;
  }

  .layer-more {
    font-size: 10px;
    color: var(--text-muted);
    padding: 2px 4px;
  }

  .indicators {
    display: flex;
    gap: var(--space-2);
  }

  .indicator {
    width: 30px;
    height: 6px;
    background: var(--surface-2);
    border-radius: 3px;
    overflow: hidden;
  }

  .indicator-bar {
    height: 100%;
    width: calc(var(--level) * 20%);
    border-radius: 3px;
    transition: width var(--duration-normal) var(--ease-water);
  }

  .indicator.toxicity .indicator-bar {
    background: linear-gradient(90deg, var(--glow-amber), var(--glow-coral));
  }

  .indicator.nutrient .indicator-bar {
    background: linear-gradient(90deg, var(--glow-teal), var(--glow-cyan));
  }

  .tags {
    display: flex;
    gap: var(--space-1);
    flex-wrap: wrap;
    margin-top: var(--space-2);
  }

  .tag {
    font-size: 10px;
    padding: 2px 6px;
    background: var(--surface-2);
    border-radius: var(--radius-sm);
    color: var(--text-muted);
  }

  .tag-more {
    font-size: 10px;
    color: var(--text-ghost);
    padding: 2px 4px;
  }
</style>
