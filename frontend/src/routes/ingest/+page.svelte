<script lang="ts">
  import { onMount } from 'svelte';
  import { api } from '$lib/api/client';
  import ContextPreview from '$lib/components/ingest/ContextPreview.svelte';
  import EntryCard from '$lib/components/ingest/EntryCard.svelte';
  import PatternAlerts from '$lib/components/ingest/PatternAlerts.svelte';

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

  interface ContextMemory {
    id: string;
    date: string;
    layers: string;
    preview: string;
    toxicity: number;
    nutrient: number;
    tags: string;
  }

  interface PatternAnalysis {
    reinforcement: string[];
    contradiction: string[];
    evolution: string[];
    new_patterns: string[];
  }

  // State
  let rawText = $state('');
  let sourceHint = $state<string>('');
  let dateHint = $state<string>('');
  let stage = $state<'input' | 'analyzing' | 'context' | 'parsing' | 'preview' | 'saving' | 'done'>('input');
  let error = $state<string | null>(null);
  let isAvailable = $state(true);
  let statusMessage = $state('');

  // Analysis results
  let contextMemories = $state<ContextMemory[]>([]);
  let contextCollapsed = $state(false);

  // Parse results
  let entries = $state<MemoryEntry[]>([]);
  let patternAnalysis = $state<PatternAnalysis>({
    reinforcement: [],
    contradiction: [],
    evolution: [],
    new_patterns: []
  });

  // Save results
  let savedIds = $state<string[]>([]);
  let saveErrors = $state<Array<{ index: number; error: string }>>([]);

  const sourceTypes = [
    { value: '', label: 'Auto-detect' },
    { value: 'journal', label: 'Journal' },
    { value: 'voice_memo', label: 'Voice Memo' },
    { value: 'conversation', label: 'Conversation' },
    { value: 'dream', label: 'Dream' },
    { value: 'note', label: 'Note' },
    { value: 'artifact', label: 'Artifact' },
    { value: 'reflection', label: 'Reflection' },
    { value: 'observation', label: 'Observation' }
  ];

  onMount(async () => {
    try {
      const status = await api.getIngestStatus();
      isAvailable = status.available;
      statusMessage = status.message;
    } catch (e) {
      isAvailable = false;
      statusMessage = 'Failed to check ingestion status';
    }
  });

  async function handleAnalyze() {
    if (!rawText.trim()) {
      error = 'Please enter some text to process';
      return;
    }

    error = null;
    stage = 'analyzing';

    try {
      const result = await api.analyzeIngestText(
        rawText,
        sourceHint || undefined,
        dateHint || undefined
      );
      contextMemories = result.context_memories;
      stage = 'context';
    } catch (e) {
      error = e instanceof Error ? e.message : 'Analysis failed';
      stage = 'input';
    }
  }

  async function handleParse() {
    error = null;
    stage = 'parsing';

    try {
      const result = await api.parseIngestText(
        rawText,
        sourceHint || undefined,
        dateHint || undefined,
        contextMemories.map(m => m.id)
      );
      entries = result.entries;
      patternAnalysis = result.pattern_analysis;
      stage = 'preview';
    } catch (e) {
      error = e instanceof Error ? e.message : 'Parsing failed';
      stage = 'context';
    }
  }

  function handleUpdateEntry(index: number, updated: MemoryEntry) {
    entries = entries.map((e, i) => i === index ? updated : e);
  }

  function handleRemoveEntry(index: number) {
    entries = entries.filter((_, i) => i !== index);
  }

  async function handleSave() {
    if (entries.length === 0) {
      error = 'No entries to save';
      return;
    }

    error = null;
    stage = 'saving';

    try {
      const result = await api.saveIngestEntries(
        entries.map(e => ({
          timestamp_actual: e.timestamp_actual,
          timestamp_confidence: e.timestamp_confidence,
          source_type: e.source_type,
          raw: e.raw,
          layers: e.layers,
          tags: e.tags,
          toxicity: e.toxicity,
          nutrient_density: e.nutrient_density,
          decay_state: e.decay_state,
          pool_reaction: e.suggested_pool_reaction || undefined,
          linked_matter: e.linked_matter || undefined
        }))
      );
      savedIds = result.saved_ids;
      saveErrors = result.errors;
      stage = 'done';
    } catch (e) {
      error = e instanceof Error ? e.message : 'Save failed';
      stage = 'preview';
    }
  }

  function handleReset() {
    rawText = '';
    sourceHint = '';
    dateHint = '';
    contextMemories = [];
    entries = [];
    patternAnalysis = { reinforcement: [], contradiction: [], evolution: [], new_patterns: [] };
    savedIds = [];
    saveErrors = [];
    error = null;
    stage = 'input';
  }

  function handleIngestMore() {
    rawText = '';
    sourceHint = '';
    dateHint = '';
    contextMemories = [];
    entries = [];
    patternAnalysis = { reinforcement: [], contradiction: [], evolution: [], new_patterns: [] };
    savedIds = [];
    saveErrors = [];
    error = null;
    stage = 'input';
  }
</script>

<div class="ingest-page animate-fade-in">
  <header class="page-header">
    <div>
      <h1>Ingest</h1>
      <p class="muted">Raw text parsing with context awareness</p>
    </div>
    {#if stage !== 'input'}
      <button class="btn-secondary" onclick={handleReset}>
        Start Over
      </button>
    {/if}
  </header>

  {#if !isAvailable}
    <div class="status-warning">
      {statusMessage}
    </div>
  {/if}

  {#if error}
    <div class="error-message">
      {error}
    </div>
  {/if}

  <!-- Stage: Input -->
  {#if stage === 'input'}
    <div class="input-section">
      <div class="input-main">
        <label for="raw-text" class="input-label">Paste raw text</label>
        <textarea
          id="raw-text"
          class="raw-textarea"
          bind:value={rawText}
          placeholder="Paste voice memo transcript, journal entry, conversation notes, dream log, or any text that needs to become memory matter..."
          rows={12}
        ></textarea>
      </div>

      <div class="input-options">
        <div class="option-field">
          <label for="source-type">Source Type (optional)</label>
          <select id="source-type" bind:value={sourceHint}>
            {#each sourceTypes as type}
              <option value={type.value}>{type.label}</option>
            {/each}
          </select>
        </div>
        <div class="option-field">
          <label for="date-hint">Date Context (optional)</label>
          <input
            id="date-hint"
            type="text"
            bind:value={dateHint}
            placeholder="e.g., December 2024, last week..."
          />
        </div>
      </div>

      <div class="input-actions">
        <button
          class="btn-primary"
          onclick={handleAnalyze}
          disabled={!rawText.trim() || !isAvailable}
        >
          Retrieve Context
        </button>
      </div>
    </div>
  {/if}

  <!-- Stage: Analyzing -->
  {#if stage === 'analyzing'}
    <div class="loading-section">
      <div class="loading-spinner"></div>
      <p>Analyzing text and retrieving relevant context...</p>
    </div>
  {/if}

  <!-- Stage: Context -->
  {#if stage === 'context'}
    <div class="context-section">
      <ContextPreview
        memories={contextMemories}
        isCollapsed={contextCollapsed}
        onToggle={() => contextCollapsed = !contextCollapsed}
      />

      <div class="context-info">
        <p>
          {#if contextMemories.length > 0}
            Found {contextMemories.length} relevant memories for pattern matching.
          {:else}
            No matching context found. Proceeding without pool awareness.
          {/if}
        </p>
      </div>

      <div class="context-actions">
        <button class="btn-secondary" onclick={() => stage = 'input'}>
          Back to Edit
        </button>
        <button class="btn-primary" onclick={handleParse}>
          Parse with LLM
        </button>
      </div>
    </div>
  {/if}

  <!-- Stage: Parsing -->
  {#if stage === 'parsing'}
    <div class="loading-section">
      <div class="loading-spinner"></div>
      <p>Parsing text with LLM... This may take a moment.</p>
    </div>
  {/if}

  <!-- Stage: Preview -->
  {#if stage === 'preview'}
    <div class="preview-section">
      <div class="preview-header">
        <h2>Extracted Entries ({entries.length})</h2>
        <p class="muted">Review and edit before saving to pool</p>
      </div>

      <PatternAlerts patterns={patternAnalysis} />

      <div class="entries-list">
        {#each entries as entry, index (index)}
          <EntryCard
            {entry}
            {index}
            onUpdate={handleUpdateEntry}
            onRemove={handleRemoveEntry}
          />
        {/each}
      </div>

      {#if entries.length === 0}
        <div class="no-entries">
          No entries extracted. Try adjusting the input or adding more context.
        </div>
      {/if}

      <div class="preview-actions">
        <button class="btn-secondary" onclick={() => stage = 'context'}>
          Back to Context
        </button>
        <button
          class="btn-primary"
          onclick={handleSave}
          disabled={entries.length === 0}
        >
          Save to Pool ({entries.length} entries)
        </button>
      </div>
    </div>
  {/if}

  <!-- Stage: Saving -->
  {#if stage === 'saving'}
    <div class="loading-section">
      <div class="loading-spinner"></div>
      <p>Saving entries to pool...</p>
    </div>
  {/if}

  <!-- Stage: Done -->
  {#if stage === 'done'}
    <div class="done-section">
      <div class="success-icon">+</div>
      <h2>Ingestion Complete</h2>

      {#if savedIds.length > 0}
        <div class="saved-summary">
          <p>Saved {savedIds.length} entries:</p>
          <div class="saved-ids">
            {#each savedIds as id}
              <span class="saved-id">{id}</span>
            {/each}
          </div>
        </div>
      {/if}

      {#if saveErrors.length > 0}
        <div class="save-errors">
          <p>Failed to save {saveErrors.length} entries:</p>
          {#each saveErrors as err}
            <div class="save-error">Entry {err.index + 1}: {err.error}</div>
          {/each}
        </div>
      {/if}

      <div class="done-actions">
        <button class="btn-primary" onclick={handleIngestMore}>
          Ingest More
        </button>
        <a href="/matter" class="btn-secondary">
          View Matter
        </a>
      </div>
    </div>
  {/if}
</div>

<style>
  .ingest-page {
    max-width: 900px;
    margin: 0 auto;
    padding: var(--space-6);
  }

  .page-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: var(--space-8);
  }

  .page-header h1 {
    margin: 0;
    font-size: var(--text-2xl);
    font-weight: 500;
    color: var(--text-primary);
  }

  .page-header .muted {
    margin: var(--space-1) 0 0 0;
    font-size: var(--text-sm);
    color: var(--text-muted);
  }

  .status-warning {
    padding: var(--space-4);
    background: rgba(251, 191, 36, 0.1);
    border: 1px solid var(--glow-amber);
    border-radius: var(--radius-md);
    color: var(--glow-amber);
    margin-bottom: var(--space-6);
  }

  .error-message {
    padding: var(--space-4);
    background: rgba(244, 114, 94, 0.1);
    border: 1px solid var(--glow-coral);
    border-radius: var(--radius-md);
    color: var(--glow-coral);
    margin-bottom: var(--space-6);
  }

  /* Input Section */
  .input-section {
    display: flex;
    flex-direction: column;
    gap: var(--space-6);
  }

  .input-main {
    display: flex;
    flex-direction: column;
    gap: var(--space-2);
  }

  .input-label {
    font-size: var(--text-sm);
    color: var(--text-secondary);
  }

  .raw-textarea {
    width: 100%;
    padding: var(--space-4);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-primary);
    font-size: var(--text-sm);
    font-family: inherit;
    line-height: 1.6;
    resize: vertical;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .raw-textarea:focus {
    outline: none;
    border-color: var(--glow-cyan);
  }

  .raw-textarea::placeholder {
    color: var(--text-muted);
  }

  .input-options {
    display: flex;
    gap: var(--space-4);
  }

  .option-field {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: var(--space-2);
  }

  .option-field label {
    font-size: var(--text-xs);
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 0.05em;
  }

  .option-field select,
  .option-field input {
    padding: var(--space-2) var(--space-3);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-primary);
    font-size: var(--text-sm);
    transition: all var(--duration-fast) var(--ease-water);
  }

  .option-field select:focus,
  .option-field input:focus {
    outline: none;
    border-color: var(--glow-cyan);
  }

  .option-field select {
    cursor: pointer;
  }

  .input-actions {
    display: flex;
    justify-content: flex-end;
  }

  /* Loading Section */
  .loading-section {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: var(--space-16);
    gap: var(--space-4);
  }

  .loading-spinner {
    width: 40px;
    height: 40px;
    border: 3px solid var(--border-subtle);
    border-top-color: var(--glow-cyan);
    border-radius: 50%;
    animation: spin 1s linear infinite;
  }

  @keyframes spin {
    to { transform: rotate(360deg); }
  }

  .loading-section p {
    color: var(--text-secondary);
    font-size: var(--text-sm);
  }

  /* Context Section */
  .context-section {
    display: flex;
    flex-direction: column;
    gap: var(--space-6);
  }

  .context-info {
    padding: var(--space-4);
    background: var(--surface-1);
    border-radius: var(--radius-md);
  }

  .context-info p {
    margin: 0;
    font-size: var(--text-sm);
    color: var(--text-secondary);
  }

  .context-actions {
    display: flex;
    justify-content: space-between;
  }

  /* Preview Section */
  .preview-section {
    display: flex;
    flex-direction: column;
    gap: var(--space-6);
  }

  .preview-header h2 {
    margin: 0;
    font-size: var(--text-lg);
    font-weight: 500;
    color: var(--text-primary);
  }

  .preview-header .muted {
    margin: var(--space-1) 0 0 0;
    font-size: var(--text-sm);
    color: var(--text-muted);
  }

  .entries-list {
    display: flex;
    flex-direction: column;
    gap: var(--space-4);
  }

  .no-entries {
    padding: var(--space-8);
    text-align: center;
    color: var(--text-muted);
    font-style: italic;
  }

  .preview-actions {
    display: flex;
    justify-content: space-between;
    padding-top: var(--space-4);
    border-top: 1px solid var(--border-subtle);
  }

  /* Done Section */
  .done-section {
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: var(--space-12);
    gap: var(--space-6);
    text-align: center;
  }

  .success-icon {
    width: 64px;
    height: 64px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--glow-teal);
    border-radius: 50%;
    font-size: var(--text-2xl);
    color: var(--void-0);
  }

  .done-section h2 {
    margin: 0;
    font-size: var(--text-xl);
    font-weight: 500;
    color: var(--text-primary);
  }

  .saved-summary {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: var(--space-3);
  }

  .saved-summary p {
    margin: 0;
    color: var(--text-secondary);
  }

  .saved-ids {
    display: flex;
    flex-wrap: wrap;
    gap: var(--space-2);
    justify-content: center;
  }

  .saved-id {
    padding: var(--space-1) var(--space-2);
    background: var(--surface-1);
    border: 1px solid var(--glow-cyan);
    border-radius: var(--radius-sm);
    color: var(--glow-cyan);
    font-family: monospace;
    font-size: var(--text-xs);
  }

  .save-errors {
    padding: var(--space-4);
    background: rgba(244, 114, 94, 0.1);
    border: 1px solid var(--glow-coral);
    border-radius: var(--radius-md);
    text-align: left;
  }

  .save-errors p {
    margin: 0 0 var(--space-2) 0;
    color: var(--glow-coral);
  }

  .save-error {
    font-size: var(--text-sm);
    color: var(--text-secondary);
  }

  .done-actions {
    display: flex;
    gap: var(--space-4);
  }

  /* Buttons */
  .btn-primary,
  .btn-secondary {
    padding: var(--space-3) var(--space-6);
    border-radius: var(--radius-md);
    font-size: var(--text-sm);
    font-weight: 500;
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
    text-decoration: none;
    display: inline-flex;
    align-items: center;
    justify-content: center;
  }

  .btn-primary {
    background: var(--glow-cyan);
    border: 1px solid var(--glow-cyan);
    color: var(--void-0);
  }

  .btn-primary:hover:not(:disabled) {
    filter: brightness(1.1);
  }

  .btn-primary:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  .btn-secondary {
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    color: var(--text-secondary);
  }

  .btn-secondary:hover {
    background: var(--surface-2);
    color: var(--text-primary);
  }
</style>
