<script lang="ts">
  import type { ImageResult } from '$lib/stores/vision';

  let {
    result,
    expanded = false
  }: {
    result: ImageResult;
    expanded?: boolean;
  } = $props();

  let showDescription = $state(expanded);

  const tags = $derived(
    result.tags.split(',').map(t => t.trim()).filter(t => t)
  );

  const layers = $derived(
    result.layers.split('|').map(l => l.trim()).filter(l => l)
  );

  function toggleDescription() {
    showDescription = !showDescription;
  }

  function getLayerColor(layer: string): string {
    const colors: Record<string, string> = {
      work: 'var(--glow-amber)',
      self: 'var(--glow-cyan)',
      relational: 'var(--glow-violet)',
      environmental: 'var(--glow-teal)',
      financial: 'var(--glow-coral)'
    };
    return colors[layer] || 'var(--text-muted)';
  }

  function getConfidenceLabel(conf: string): string {
    const labels: Record<string, string> = {
      exact: 'Exact',
      month: 'Approx',
      fuzzy: 'Unknown'
    };
    return labels[conf] || conf;
  }
</script>

<div class="result-card">
  <div class="card-header">
    <div class="file-info">
      <span class="filename">{result.filename}</span>
      <span class="timestamp">
        {result.timestamp_actual || 'No date'}
        <span class="confidence">({getConfidenceLabel(result.timestamp_confidence)})</span>
      </span>
    </div>
    <button class="toggle-btn" onclick={toggleDescription} type="button">
      {showDescription ? 'Less' : 'More'}
    </button>
  </div>

  <div class="scores-row">
    <div class="score">
      <span class="score-label">Toxicity</span>
      <div class="score-bar">
        <div
          class="score-fill toxicity"
          style="width: {(result.toxicity / 5) * 100}%"
        ></div>
      </div>
      <span class="score-value">{result.toxicity}/5</span>
    </div>
    <div class="score">
      <span class="score-label">Nutrient</span>
      <div class="score-bar">
        <div
          class="score-fill nutrient"
          style="width: {(result.nutrient_density / 5) * 100}%"
        ></div>
      </div>
      <span class="score-value">{result.nutrient_density}/5</span>
    </div>
    <div class="decay-state">
      <span class="decay-badge" data-state={result.decay_state}>
        {result.decay_state}
      </span>
    </div>
  </div>

  <div class="layers-row">
    {#each layers as layer}
      <span class="layer-badge" style="--layer-color: {getLayerColor(layer)}">
        {layer}
      </span>
    {/each}
    {#if result.people_count > 0}
      <span class="people-badge">
        {result.people_count} {result.people_count === 1 ? 'person' : 'people'}
      </span>
    {/if}
  </div>

  <div class="tags-row">
    {#each tags as tag}
      <span class="tag">{tag}</span>
    {/each}
  </div>

  {#if showDescription}
    <div class="description-section">
      <h4>Vision Analysis</h4>
      <p class="description">{result.description}</p>

      <h4>Synthesis</h4>
      <p class="synthesis">{result.synthesis}</p>
    </div>
  {/if}
</div>

<style>
  .result-card {
    padding: var(--space-4);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    transition: border-color var(--duration-fast) var(--ease-water);
  }

  .result-card:hover {
    border-color: var(--border-visible);
  }

  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: var(--space-3);
  }

  .file-info {
    display: flex;
    flex-direction: column;
    gap: var(--space-1);
  }

  .filename {
    font-size: var(--text-sm);
    font-weight: 500;
    color: var(--text-primary);
    word-break: break-all;
  }

  .timestamp {
    font-size: var(--text-xs);
    color: var(--text-secondary);
    font-family: var(--font-mono);
  }

  .confidence {
    color: var(--text-muted);
  }

  .toggle-btn {
    padding: var(--space-1) var(--space-2);
    background: transparent;
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    color: var(--text-muted);
    font-size: var(--text-xs);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .toggle-btn:hover {
    background: var(--surface-2);
    border-color: var(--glow-cyan);
    color: var(--glow-cyan);
  }

  .scores-row {
    display: flex;
    gap: var(--space-4);
    margin-bottom: var(--space-3);
    flex-wrap: wrap;
  }

  .score {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    flex: 1;
    min-width: 120px;
  }

  .score-label {
    font-size: var(--text-xs);
    color: var(--text-muted);
    width: 50px;
  }

  .score-bar {
    flex: 1;
    height: 4px;
    background: var(--surface-0);
    border-radius: 2px;
    overflow: hidden;
  }

  .score-fill {
    height: 100%;
    border-radius: 2px;
    transition: width 0.3s var(--ease-water);
  }

  .score-fill.toxicity {
    background: var(--glow-coral);
  }

  .score-fill.nutrient {
    background: var(--glow-teal);
  }

  .score-value {
    font-size: var(--text-xs);
    color: var(--text-secondary);
    font-family: var(--font-mono);
    width: 30px;
    text-align: right;
  }

  .decay-state {
    display: flex;
    align-items: center;
  }

  .decay-badge {
    font-size: var(--text-xs);
    padding: var(--space-1) var(--space-2);
    border-radius: var(--radius-sm);
    background: var(--surface-0);
    color: var(--text-secondary);
  }

  .decay-badge[data-state="fresh"] {
    color: var(--glow-teal);
    background: rgba(65, 181, 160, 0.1);
  }

  .decay-badge[data-state="composting"] {
    color: var(--glow-amber);
    background: rgba(255, 183, 77, 0.1);
  }

  .decay-badge[data-state="inert"] {
    color: var(--text-muted);
  }

  .layers-row {
    display: flex;
    flex-wrap: wrap;
    gap: var(--space-2);
    margin-bottom: var(--space-3);
  }

  .layer-badge {
    font-size: var(--text-xs);
    padding: var(--space-1) var(--space-2);
    border-radius: var(--radius-sm);
    background: rgba(var(--layer-color), 0.1);
    color: var(--layer-color);
    border: 1px solid var(--layer-color);
    text-transform: capitalize;
  }

  .people-badge {
    font-size: var(--text-xs);
    padding: var(--space-1) var(--space-2);
    border-radius: var(--radius-sm);
    background: rgba(92, 207, 230, 0.1);
    color: var(--glow-cyan);
  }

  .tags-row {
    display: flex;
    flex-wrap: wrap;
    gap: var(--space-1);
  }

  .tag {
    font-size: var(--text-xs);
    padding: 2px var(--space-2);
    background: var(--surface-0);
    border-radius: var(--radius-sm);
    color: var(--text-muted);
  }

  .description-section {
    margin-top: var(--space-4);
    padding-top: var(--space-4);
    border-top: 1px solid var(--border-subtle);
  }

  .description-section h4 {
    font-size: var(--text-xs);
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
    color: var(--text-muted);
    margin: 0 0 var(--space-2) 0;
  }

  .description,
  .synthesis {
    font-size: var(--text-sm);
    color: var(--text-secondary);
    line-height: 1.6;
    margin: 0 0 var(--space-4) 0;
  }

  .synthesis {
    color: var(--glow-cyan);
    margin-bottom: 0;
  }
</style>
