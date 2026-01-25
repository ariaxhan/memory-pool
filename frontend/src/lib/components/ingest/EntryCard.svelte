<script lang="ts">
  import { llm } from '$lib/llm';

  interface MemoryEntry {
    timestamp_actual: string;
    timestamp_confidence: string;
    source_type: string;
    raw: string;
    layers: string;
    tags: string;
    toxicity: number;
    nutrient_density: number;
    decay_state: string;
    linked_matter: string;
    suggested_pool_reaction: string;
  }

  let {
    entry,
    index,
    onUpdate,
    onRemove
  }: {
    entry: MemoryEntry;
    index: number;
    onUpdate: (index: number, updated: MemoryEntry) => void;
    onRemove: (index: number) => void;
  } = $props();

  let isExpanded = $state(true);
  let isClassifying = $state(false);
  let llmReady = $derived(llm.isReady);

  const sourceTypes = [
    'journal',
    'voice_memo',
    'conversation',
    'dream',
    'note',
    'artifact',
    'reflection',
    'observation'
  ];

  const confidenceLevels = ['exact', 'month', 'quarter', 'fuzzy'];
  const decayStates = ['fresh', 'composting', 'inert'];
  const layerOptions = ['work', 'self', 'relational', 'environmental', 'financial'];

  function updateField(field: keyof MemoryEntry, value: string | number) {
    onUpdate(index, { ...entry, [field]: value });
  }

  function toggleLayer(layer: string) {
    const currentLayers = entry.layers.split('|').filter(l => l);
    const hasLayer = currentLayers.includes(layer);

    let newLayers: string[];
    if (hasLayer) {
      newLayers = currentLayers.filter(l => l !== layer);
    } else {
      newLayers = [...currentLayers, layer];
    }

    updateField('layers', newLayers.join('|') || 'self');
  }

  function hasLayer(layer: string): boolean {
    return entry.layers.split('|').includes(layer);
  }

  async function handleClassify() {
    if (!llmReady || isClassifying) return;

    isClassifying = true;
    try {
      const classification = await llm.classifyAll(entry.raw);
      onUpdate(index, {
        ...entry,
        layers: classification.name,
        toxicity: classification.toxicity,
        nutrient_density: classification.nutrient_density,
        tags: classification.tags,
        decay_state: classification.decay_state
      });
    } finally {
      isClassifying = false;
    }
  }
</script>

<div class="entry-card">
  <div class="card-header">
    <button class="expand-toggle" onclick={() => isExpanded = !isExpanded}>
      <span class="expand-icon">{isExpanded ? '-' : '+'}</span>
    </button>
    <span class="entry-index">Entry {index + 1}</span>
    <span class="entry-preview">{entry.raw.slice(0, 60)}...</span>
    {#if llmReady}
      <button
        class="classify-btn"
        onclick={handleClassify}
        disabled={isClassifying}
        title="Auto-classify with AI"
      >
        {isClassifying ? '...' : 'AI'}
      </button>
    {/if}
    <button class="remove-btn" onclick={() => onRemove(index)} title="Remove entry">
      x
    </button>
  </div>

  {#if isExpanded}
    <div class="card-body">
      <div class="field-row">
        <div class="field">
          <label for="date-{index}">Date</label>
          <input
            id="date-{index}"
            type="date"
            value={entry.timestamp_actual}
            oninput={(e) => updateField('timestamp_actual', (e.target as HTMLInputElement).value)}
          />
        </div>
        <div class="field">
          <label for="confidence-{index}">Confidence</label>
          <select
            id="confidence-{index}"
            value={entry.timestamp_confidence}
            onchange={(e) => updateField('timestamp_confidence', (e.target as HTMLSelectElement).value)}
          >
            {#each confidenceLevels as level}
              <option value={level}>{level}</option>
            {/each}
          </select>
        </div>
        <div class="field">
          <label for="source-{index}">Source</label>
          <select
            id="source-{index}"
            value={entry.source_type}
            onchange={(e) => updateField('source_type', (e.target as HTMLSelectElement).value)}
          >
            {#each sourceTypes as type}
              <option value={type}>{type.replace('_', ' ')}</option>
            {/each}
          </select>
        </div>
        <div class="field">
          <label for="decay-{index}">Decay</label>
          <select
            id="decay-{index}"
            value={entry.decay_state}
            onchange={(e) => updateField('decay_state', (e.target as HTMLSelectElement).value)}
          >
            {#each decayStates as state}
              <option value={state}>{state}</option>
            {/each}
          </select>
        </div>
      </div>

      <div class="field full-width">
        <label for="raw-{index}">Content</label>
        <textarea
          id="raw-{index}"
          value={entry.raw}
          oninput={(e) => updateField('raw', (e.target as HTMLTextAreaElement).value)}
          rows={4}
        ></textarea>
      </div>

      <div class="field full-width">
        <label>Layers</label>
        <div class="layer-toggles">
          {#each layerOptions as layer}
            <button
              class="layer-toggle"
              class:active={hasLayer(layer)}
              onclick={() => toggleLayer(layer)}
            >
              {layer}
            </button>
          {/each}
        </div>
      </div>

      <div class="field full-width">
        <label for="tags-{index}">Tags</label>
        <input
          id="tags-{index}"
          type="text"
          value={entry.tags}
          placeholder="tag1, tag2, tag3"
          oninput={(e) => updateField('tags', (e.target as HTMLInputElement).value)}
        />
      </div>

      <div class="field-row scores">
        <div class="field score-field">
          <label for="toxicity-{index}">Toxicity: {entry.toxicity}</label>
          <input
            id="toxicity-{index}"
            type="range"
            min="0"
            max="5"
            value={entry.toxicity}
            oninput={(e) => updateField('toxicity', parseInt((e.target as HTMLInputElement).value))}
            class="slider toxicity"
          />
        </div>
        <div class="field score-field">
          <label for="nutrient-{index}">Nutrient: {entry.nutrient_density}</label>
          <input
            id="nutrient-{index}"
            type="range"
            min="0"
            max="5"
            value={entry.nutrient_density}
            oninput={(e) => updateField('nutrient_density', parseInt((e.target as HTMLInputElement).value))}
            class="slider nutrient"
          />
        </div>
      </div>

      {#if entry.suggested_pool_reaction}
        <div class="pool-reaction">
          <span class="reaction-label">Pool Reaction:</span>
          <span class="reaction-text">{entry.suggested_pool_reaction}</span>
        </div>
      {/if}

      {#if entry.linked_matter}
        <div class="linked-matter">
          <span class="linked-label">Linked:</span>
          <span class="linked-ids">{entry.linked_matter}</span>
        </div>
      {/if}
    </div>
  {/if}
</div>

<style>
  .entry-card {
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    overflow: hidden;
  }

  .card-header {
    display: flex;
    align-items: center;
    gap: var(--space-3);
    padding: var(--space-3) var(--space-4);
    background: var(--surface-0);
    border-bottom: 1px solid var(--border-subtle);
  }

  .expand-toggle {
    width: 24px;
    height: 24px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--void-3);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    color: var(--text-muted);
    font-family: monospace;
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .expand-toggle:hover {
    background: var(--surface-2);
    color: var(--text-primary);
  }

  .entry-index {
    font-size: var(--text-sm);
    font-weight: 500;
    color: var(--glow-cyan);
  }

  .entry-preview {
    flex: 1;
    font-size: var(--text-sm);
    color: var(--text-muted);
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .classify-btn {
    padding: var(--space-1) var(--space-2);
    background: transparent;
    border: 1px solid var(--glow-violet);
    border-radius: var(--radius-sm);
    color: var(--glow-violet);
    font-size: var(--text-xs);
    font-weight: 500;
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .classify-btn:hover:not(:disabled) {
    background: rgba(167, 139, 250, 0.15);
  }

  .classify-btn:disabled {
    opacity: 0.5;
    cursor: wait;
  }

  .remove-btn {
    width: 24px;
    height: 24px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: transparent;
    border: 1px solid transparent;
    border-radius: var(--radius-sm);
    color: var(--text-muted);
    font-size: var(--text-sm);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .remove-btn:hover {
    background: var(--glow-coral);
    border-color: var(--glow-coral);
    color: var(--void-0);
  }

  .card-body {
    padding: var(--space-4);
    display: flex;
    flex-direction: column;
    gap: var(--space-4);
  }

  .field-row {
    display: flex;
    gap: var(--space-4);
    flex-wrap: wrap;
  }

  .field {
    display: flex;
    flex-direction: column;
    gap: var(--space-2);
    flex: 1;
    min-width: 120px;
  }

  .field.full-width {
    flex-basis: 100%;
  }

  .field.score-field {
    min-width: 200px;
  }

  label {
    font-size: var(--text-xs);
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 0.05em;
  }

  input[type="text"],
  input[type="date"],
  select,
  textarea {
    padding: var(--space-2) var(--space-3);
    background: var(--surface-0);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-primary);
    font-size: var(--text-sm);
    font-family: inherit;
    transition: all var(--duration-fast) var(--ease-water);
  }

  input[type="text"]:focus,
  input[type="date"]:focus,
  select:focus,
  textarea:focus {
    outline: none;
    border-color: var(--glow-cyan);
  }

  textarea {
    resize: vertical;
    line-height: 1.5;
  }

  select {
    cursor: pointer;
  }

  .layer-toggles {
    display: flex;
    gap: var(--space-2);
    flex-wrap: wrap;
  }

  .layer-toggle {
    padding: var(--space-1) var(--space-3);
    background: var(--surface-0);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    color: var(--text-secondary);
    font-size: var(--text-xs);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .layer-toggle:hover {
    background: var(--surface-2);
    color: var(--text-primary);
  }

  .layer-toggle.active {
    background: var(--glow-cyan);
    border-color: var(--glow-cyan);
    color: var(--void-0);
  }

  .slider {
    width: 100%;
    height: 6px;
    -webkit-appearance: none;
    appearance: none;
    background: var(--void-3);
    border-radius: var(--radius-sm);
    outline: none;
    cursor: pointer;
  }

  .slider::-webkit-slider-thumb {
    -webkit-appearance: none;
    appearance: none;
    width: 16px;
    height: 16px;
    border-radius: 50%;
    cursor: pointer;
  }

  .slider.toxicity::-webkit-slider-thumb {
    background: var(--glow-coral);
  }

  .slider.nutrient::-webkit-slider-thumb {
    background: var(--glow-teal);
  }

  .scores {
    margin-top: var(--space-2);
  }

  .pool-reaction,
  .linked-matter {
    padding: var(--space-3);
    background: var(--void-2);
    border-radius: var(--radius-sm);
    font-size: var(--text-sm);
  }

  .reaction-label,
  .linked-label {
    color: var(--text-muted);
    margin-right: var(--space-2);
  }

  .reaction-text {
    color: var(--text-secondary);
    font-style: italic;
  }

  .linked-ids {
    color: var(--glow-cyan);
    font-family: monospace;
  }
</style>
