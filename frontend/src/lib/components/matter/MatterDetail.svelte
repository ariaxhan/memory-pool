<script lang="ts">
  import type { MemoryMatter } from '$lib/stores/matter';
  import { deleteMatter, updateMatter } from '$lib/stores/matter';
  import { synthesis, fetchSynthesis, getSynthesisForMatter } from '$lib/stores/synthesis';
  import {
    formatDate,
    parseLayers,
    parseTags,
    getLayerColor,
    getToxicityLabel,
    getNutrientLabel,
    getDecayDisplay
  } from '$lib/utils/format';
  import { onMount } from 'svelte';

  let {
    item,
    onClose
  }: {
    item: MemoryMatter;
    onClose: () => void;
  } = $props();

  let isEditing = $state(false);
  let showDeleteConfirm = $state(false);
  let editData = $state({ ...item });

  const layers = $derived(parseLayers(item.layers));
  const tags = $derived(parseTags(item.tags));
  const decayDisplay = $derived(getDecayDisplay(item.decay_state));
  const derivedSynthesis = $derived(getSynthesisForMatter(item.id, $synthesis));

  onMount(() => {
    fetchSynthesis();
  });

  async function handleSave() {
    await updateMatter(item.id, editData);
    isEditing = false;
  }

  async function handleDelete() {
    await deleteMatter(item.id);
    onClose();
  }
</script>

<div class="matter-detail surface animate-fade-in">
  <header class="detail-header">
    <span class="detail-id mono">{item.id}</span>
    <div class="header-actions">
      {#if !isEditing}
        <button class="action-button" onclick={() => isEditing = true}>Edit</button>
      {/if}
      <button class="close-button" onclick={onClose}>✕</button>
    </div>
  </header>

  <div class="detail-content">
    {#if isEditing}
      <!-- Edit mode -->
      <div class="edit-form">
        <div class="field">
          <label>Name</label>
          <input type="text" bind:value={editData.name} placeholder="evocative name" />
        </div>
        <div class="field">
          <label>Content</label>
          <textarea bind:value={editData.raw} rows="4"></textarea>
        </div>
        <div class="field">
          <label>Layers (pipe-separated)</label>
          <input type="text" bind:value={editData.layers} placeholder="work|self" />
        </div>
        <div class="field">
          <label>Tags (comma-separated)</label>
          <input type="text" bind:value={editData.tags} placeholder="tag1, tag2" />
        </div>
        <div class="field-row">
          <div class="field">
            <label>Toxicity</label>
            <input type="number" min="0" max="5" bind:value={editData.toxicity} />
          </div>
          <div class="field">
            <label>Nutrient</label>
            <input type="number" min="0" max="5" bind:value={editData.nutrient_density} />
          </div>
        </div>
        <div class="edit-actions">
          <button class="cancel-button" onclick={() => { isEditing = false; editData = { ...item }; }}>
            Cancel
          </button>
          <button class="save-button" onclick={handleSave}>Save</button>
        </div>
      </div>
    {:else}
      <!-- View mode -->
      {#if item.name}
        <section class="name-section">
          <h2 class="matter-name">{item.name}</h2>
        </section>
      {/if}

      <section class="content-section">
        <p class="raw-content">{item.raw}</p>
      </section>

      <section class="meta-section">
        <div class="meta-grid">
          <div class="meta-item">
            <span class="meta-label">Date</span>
            <span class="meta-value mono">{formatDate(item.timestamp_actual)}</span>
          </div>
          <div class="meta-item">
            <span class="meta-label">Source</span>
            <span class="meta-value">{item.source_type}</span>
          </div>
          <div class="meta-item">
            <span class="meta-label">Confidence</span>
            <span class="meta-value">{item.timestamp_confidence}</span>
          </div>
          <div class="meta-item">
            <span class="meta-label">Decay</span>
            <span class="meta-value" style="color: {decayDisplay.color}">{decayDisplay.label}</span>
          </div>
        </div>
      </section>

      <section class="indicators-section">
        <div class="indicator-row">
          <span class="indicator-label">Toxicity</span>
          <div class="indicator-bar-container">
            <div
              class="indicator-bar toxicity"
              style="width: {item.toxicity * 20}%"
            ></div>
          </div>
          <span class="indicator-value">{item.toxicity}/5</span>
          <span class="indicator-text muted">{getToxicityLabel(item.toxicity)}</span>
        </div>
        <div class="indicator-row">
          <span class="indicator-label">Nutrient</span>
          <div class="indicator-bar-container">
            <div
              class="indicator-bar nutrient"
              style="width: {item.nutrient_density * 20}%"
            ></div>
          </div>
          <span class="indicator-value">{item.nutrient_density}/5</span>
          <span class="indicator-text muted">{getNutrientLabel(item.nutrient_density)}</span>
        </div>
      </section>

      <section class="layers-section">
        <h4 class="section-title">Layers</h4>
        <div class="layer-list">
          {#each layers as layer}
            <span
              class="layer-chip"
              style="--layer-color: {getLayerColor(layer)}"
            >
              {layer}
            </span>
          {/each}
        </div>
      </section>

      {#if tags.length > 0}
        <section class="tags-section">
          <h4 class="section-title">Tags</h4>
          <div class="tag-list">
            {#each tags as tag}
              <span class="tag-chip">{tag}</span>
            {/each}
          </div>
        </section>
      {/if}

      {#if item.pool_reaction}
        <section class="reaction-section">
          <h4 class="section-title">Pool Reaction</h4>
          <p class="reaction-text">{item.pool_reaction}</p>
        </section>
      {/if}

      {#if derivedSynthesis.length > 0}
        <section class="synthesis-section">
          <h4 class="section-title">Derived Synthesis</h4>
          <div class="synthesis-list">
            {#each derivedSynthesis as syn}
              <div class="synthesis-item">
                <span class="synthesis-type">{syn.type}</span>
                <span class="synthesis-label">{syn.label}</span>
              </div>
            {/each}
          </div>
        </section>
      {/if}

      <div class="danger-zone">
        {#if showDeleteConfirm}
          <div class="delete-confirm">
            <p>Delete this matter permanently?</p>
            <div class="confirm-actions">
              <button class="cancel-button" onclick={() => showDeleteConfirm = false}>Cancel</button>
              <button class="delete-button" onclick={handleDelete}>Delete</button>
            </div>
          </div>
        {:else}
          <button class="delete-trigger" onclick={() => showDeleteConfirm = true}>
            Delete Matter
          </button>
        {/if}
      </div>
    {/if}
  </div>
</div>

<style>
  .matter-detail {
    height: 100%;
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }

  .detail-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: var(--space-4);
    border-bottom: 1px solid var(--border-subtle);
  }

  .detail-id {
    font-size: var(--text-sm);
    color: var(--glow-cyan);
  }

  .header-actions {
    display: flex;
    gap: var(--space-2);
  }

  .action-button {
    padding: var(--space-1) var(--space-3);
    background: var(--surface-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    color: var(--text-secondary);
    font-size: var(--text-xs);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .action-button:hover {
    background: var(--surface-3);
    color: var(--text-primary);
  }

  .close-button {
    width: 28px;
    height: 28px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: none;
    border: none;
    color: var(--text-muted);
    cursor: pointer;
    font-size: var(--text-sm);
    transition: color var(--duration-fast) var(--ease-water);
  }

  .close-button:hover {
    color: var(--text-primary);
  }

  .detail-content {
    flex: 1;
    overflow-y: auto;
    padding: var(--space-4);
    display: flex;
    flex-direction: column;
    gap: var(--space-6);
  }

  .section-title {
    font-size: var(--text-xs);
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
    color: var(--text-muted);
    margin-bottom: var(--space-2);
  }

  .name-section {
    margin-bottom: var(--space-2);
  }

  .matter-name {
    font-size: var(--text-lg);
    font-weight: 500;
    color: var(--glow-amber);
    font-style: italic;
    margin: 0;
  }

  .content-section .raw-content {
    font-size: var(--text-base);
    line-height: var(--leading-relaxed);
    color: var(--text-primary);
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

  .meta-label {
    font-size: var(--text-xs);
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
  }

  .meta-value {
    font-size: var(--text-sm);
    color: var(--text-secondary);
    text-transform: capitalize;
  }

  .indicators-section {
    display: flex;
    flex-direction: column;
    gap: var(--space-3);
  }

  .indicator-row {
    display: grid;
    grid-template-columns: 60px 1fr auto auto;
    align-items: center;
    gap: var(--space-3);
  }

  .indicator-label {
    font-size: var(--text-xs);
    color: var(--text-muted);
  }

  .indicator-bar-container {
    height: 6px;
    background: var(--surface-2);
    border-radius: 3px;
    overflow: hidden;
  }

  .indicator-bar {
    height: 100%;
    border-radius: 3px;
  }

  .indicator-bar.toxicity {
    background: linear-gradient(90deg, var(--glow-amber), var(--glow-coral));
  }

  .indicator-bar.nutrient {
    background: linear-gradient(90deg, var(--glow-teal), var(--glow-cyan));
  }

  .indicator-value {
    font-size: var(--text-xs);
    font-family: var(--font-mono);
    color: var(--text-secondary);
  }

  .indicator-text {
    font-size: var(--text-xs);
    min-width: 60px;
  }

  .layer-list,
  .tag-list {
    display: flex;
    gap: var(--space-2);
    flex-wrap: wrap;
  }

  .layer-chip {
    font-size: var(--text-sm);
    padding: var(--space-1) var(--space-3);
    background: color-mix(in srgb, var(--layer-color) 15%, transparent);
    border: 1px solid color-mix(in srgb, var(--layer-color) 30%, transparent);
    border-radius: var(--radius-md);
    color: var(--layer-color);
    text-transform: capitalize;
  }

  .tag-chip {
    font-size: var(--text-sm);
    padding: var(--space-1) var(--space-3);
    background: var(--surface-2);
    border-radius: var(--radius-md);
    color: var(--text-secondary);
  }

  .reaction-text {
    font-size: var(--text-sm);
    color: var(--text-secondary);
    font-style: italic;
  }

  .synthesis-list {
    display: flex;
    flex-direction: column;
    gap: var(--space-2);
  }

  .synthesis-item {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    padding: var(--space-2);
    background: var(--surface-1);
    border-radius: var(--radius-sm);
  }

  .synthesis-type {
    font-size: var(--text-xs);
    padding: 2px 6px;
    background: var(--glow-teal);
    color: var(--void-0);
    border-radius: var(--radius-sm);
    text-transform: capitalize;
  }

  .synthesis-label {
    font-size: var(--text-sm);
    color: var(--text-primary);
  }

  .danger-zone {
    margin-top: auto;
    padding-top: var(--space-4);
    border-top: 1px solid var(--border-subtle);
  }

  .delete-trigger {
    width: 100%;
    padding: var(--space-2);
    background: none;
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-muted);
    font-size: var(--text-sm);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .delete-trigger:hover {
    border-color: var(--glow-coral);
    color: var(--glow-coral);
  }

  .delete-confirm {
    text-align: center;
  }

  .delete-confirm p {
    font-size: var(--text-sm);
    color: var(--text-secondary);
    margin-bottom: var(--space-3);
  }

  .confirm-actions {
    display: flex;
    gap: var(--space-2);
    justify-content: center;
  }

  .cancel-button,
  .save-button,
  .delete-button {
    padding: var(--space-2) var(--space-4);
    border-radius: var(--radius-md);
    font-size: var(--text-sm);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .cancel-button {
    background: var(--surface-2);
    border: 1px solid var(--border-subtle);
    color: var(--text-secondary);
  }

  .save-button {
    background: var(--glow-teal);
    border: none;
    color: var(--void-0);
  }

  .delete-button {
    background: var(--glow-coral);
    border: none;
    color: var(--void-0);
  }

  /* Edit form styles */
  .edit-form {
    display: flex;
    flex-direction: column;
    gap: var(--space-4);
  }

  .field {
    display: flex;
    flex-direction: column;
    gap: var(--space-1);
  }

  .field label {
    font-size: var(--text-xs);
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
  }

  .field input,
  .field textarea {
    padding: var(--space-2) var(--space-3);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-primary);
    font-family: inherit;
    font-size: var(--text-sm);
  }

  .field input:focus,
  .field textarea:focus {
    outline: none;
    border-color: var(--glow-cyan);
  }

  .field-row {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: var(--space-3);
  }

  .edit-actions {
    display: flex;
    gap: var(--space-2);
    justify-content: flex-end;
  }
</style>
