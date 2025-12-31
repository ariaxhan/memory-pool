<script lang="ts">
  import DropZone from '$lib/components/import/DropZone.svelte';
  import CsvPreview from '$lib/components/import/CsvPreview.svelte';
  import ValidationErrors from '$lib/components/import/ValidationErrors.svelte';
  import { parseCSV, validateMatterRows, type ParsedRow, type ValidationError } from '$lib/utils/csv';
  import { importMatter } from '$lib/stores/matter';

  let parsedData = $state<ParsedRow[]>([]);
  let validationErrors = $state<ValidationError[]>([]);
  let isImporting = $state(false);
  let importResult = $state<{ imported: number; errors: any[] } | null>(null);
  let showSuccess = $state(false);

  // Computed: only actual errors block import, not warnings
  const blockingErrors = $derived(validationErrors.filter(e => e.severity !== 'warning'));
  
  // Computed: count of valid rows that will actually be imported
  const validRowCount = $derived(parsedData.filter(row => !row._invalidTimestamp).length);

  async function handleFileLoad(content: string) {
    importResult = null;
    showSuccess = false;

    const rows = parseCSV(content);
    parsedData = rows;

    const errors = validateMatterRows(rows);
    validationErrors = errors;
  }

  async function handleImport() {
    if (blockingErrors.length > 0) return;

    isImporting = true;
    try {
      // Filter out rows with invalid timestamps before importing
      const validRows = parsedData.filter(row => !row._invalidTimestamp);
      
      const result = await importMatter(validRows);
      importResult = result;

      if (result.errors.length === 0) {
        showSuccess = true;
        // Reset after success animation
        setTimeout(() => {
          parsedData = [];
          validationErrors = [];
          showSuccess = false;
        }, 2000);
      }
    } catch (error) {
      console.error('Import failed:', error);
    } finally {
      isImporting = false;
    }
  }

  function handleClear() {
    parsedData = [];
    validationErrors = [];
    importResult = null;
    showSuccess = false;
  }
</script>

<div class="import-page animate-fade-in">
  <header class="page-header">
    <h1>Import</h1>
    <p class="muted">Feed memory matter into the pool</p>
  </header>

  <div class="import-layout">
    <!-- Drop zone section -->
    <section class="drop-section">
      <DropZone onFileLoad={handleFileLoad} {showSuccess} />

      <div class="format-hint surface p-4">
        <h4>Expected CSV Format</h4>
        <code class="mono">
          timestamp_actual, source_type, raw, layers, tags, toxicity, nutrient_density
        </code>
        <p class="muted mt-2">
          Optional: timestamp_confidence, source_date, decay_state, pool_reaction, linked_matter
        </p>
      </div>
    </section>

    <!-- Preview section -->
    {#if parsedData.length > 0}
      <section class="preview-section animate-fade-in-up">
        <div class="preview-header">
          <h3>Preview</h3>
          <span class="mono">{parsedData.length} rows</span>
        </div>

        {#if validationErrors.length > 0}
          <ValidationErrors errors={validationErrors} />
        {/if}

        <CsvPreview rows={parsedData} errors={validationErrors} />

        <div class="import-actions">
          <button class="clear-button" onclick={handleClear}>
            Clear
          </button>
          <button
            class="import-button"
            onclick={handleImport}
            disabled={blockingErrors.length > 0 || isImporting}
          >
            {#if isImporting}
              <span class="button-spinner"></span>
              Importing...
            {:else}
              Import {validRowCount} {validRowCount !== parsedData.length ? `of ${parsedData.length}` : ''} entries
            {/if}
          </button>
        </div>

        {#if importResult && importResult.errors.length > 0}
          <div class="import-errors surface p-4 mt-4">
            <h4 class="error-title">Import Errors</h4>
            {#each importResult.errors as error}
              <p class="error-item mono">Row {error.row}: {error.error}</p>
            {/each}
          </div>
        {/if}
      </section>
    {/if}
  </div>
</div>

<style>
  .import-page {
    max-width: 1200px;
    margin: 0 auto;
  }

  .page-header {
    margin-bottom: var(--space-8);
  }

  .page-header h1 {
    margin-bottom: var(--space-2);
  }

  .import-layout {
    display: flex;
    flex-direction: column;
    gap: var(--space-8);
  }

  .drop-section {
    display: flex;
    flex-direction: column;
    gap: var(--space-4);
  }

  .format-hint {
    max-width: 600px;
  }

  .format-hint h4 {
    font-size: var(--text-sm);
    font-weight: 500;
    color: var(--text-secondary);
    margin-bottom: var(--space-2);
  }

  .format-hint code {
    font-size: var(--text-xs);
    color: var(--glow-amber);
  }

  .preview-section {
    display: flex;
    flex-direction: column;
    gap: var(--space-4);
  }

  .preview-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  .preview-header h3 {
    font-size: var(--text-lg);
  }

  .import-actions {
    display: flex;
    gap: var(--space-3);
    justify-content: flex-end;
  }

  .clear-button {
    padding: var(--space-3) var(--space-5);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-secondary);
    cursor: pointer;
    transition: all var(--duration-normal) var(--ease-water);
  }

  .clear-button:hover {
    background: var(--surface-2);
    color: var(--text-primary);
  }

  .import-button {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    padding: var(--space-3) var(--space-5);
    background: var(--glow-teal);
    border: none;
    border-radius: var(--radius-md);
    color: var(--void-0);
    font-weight: 500;
    cursor: pointer;
    transition: all var(--duration-normal) var(--ease-water);
  }

  .import-button:hover:not(:disabled) {
    background: var(--glow-cyan);
    box-shadow: var(--shadow-glow-md) var(--glow-cyan);
  }

  .import-button:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  .button-spinner {
    width: 16px;
    height: 16px;
    border: 2px solid var(--void-0);
    border-top-color: transparent;
    border-radius: 50%;
    animation: spin 0.8s linear infinite;
  }

  @keyframes spin {
    to { transform: rotate(360deg); }
  }

  .import-errors {
    background: rgba(232, 90, 90, 0.1);
    border-color: var(--glow-coral);
  }

  .error-title {
    font-size: var(--text-sm);
    color: var(--glow-coral);
    margin-bottom: var(--space-2);
  }

  .error-item {
    font-size: var(--text-xs);
    color: var(--text-secondary);
    margin-bottom: var(--space-1);
  }
</style>
