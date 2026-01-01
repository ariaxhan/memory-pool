<script lang="ts">
  let {
    onUpload
  }: {
    onUpload: (data: unknown[]) => void;
  } = $props();

  let isDragging = $state(false);
  let error = $state<string | null>(null);
  let previewCount = $state<number | null>(null);
  let fileName = $state<string | null>(null);

  function handleDragOver(e: DragEvent) {
    e.preventDefault();
    isDragging = true;
  }

  function handleDragLeave() {
    isDragging = false;
  }

  function handleDrop(e: DragEvent) {
    e.preventDefault();
    isDragging = false;

    const files = e.dataTransfer?.files;
    if (files && files.length > 0) {
      processFile(files[0]);
    }
  }

  function handleFileSelect(e: Event) {
    const input = e.target as HTMLInputElement;
    if (input.files && input.files.length > 0) {
      processFile(input.files[0]);
    }
  }

  async function processFile(file: File) {
    error = null;
    previewCount = null;
    fileName = null;

    if (!file.name.endsWith('.json')) {
      error = 'Please upload a JSON file';
      return;
    }

    try {
      const text = await file.text();
      const data = JSON.parse(text);

      if (!Array.isArray(data)) {
        error = 'JSON must be an array of listening entries';
        return;
      }

      // Validate structure
      const validEntries = data.filter(
        (entry) =>
          entry.ts && entry.master_metadata_track_name
      );

      if (validEntries.length === 0) {
        error = 'No valid Spotify Extended History entries found';
        return;
      }

      fileName = file.name;
      previewCount = validEntries.length;

    } catch (e) {
      error = 'Failed to parse JSON file';
    }
  }

  async function handleUpload() {
    if (!fileName) return;

    // Re-read and upload
    const input = document.getElementById('json-input') as HTMLInputElement;
    if (input.files && input.files.length > 0) {
      const text = await input.files[0].text();
      const data = JSON.parse(text);
      onUpload(data);
    }
  }

  function clearFile() {
    fileName = null;
    previewCount = null;
    error = null;
    const input = document.getElementById('json-input') as HTMLInputElement;
    if (input) input.value = '';
  }
</script>

<div class="json-upload">
  <div
    class="drop-zone"
    class:dragging={isDragging}
    class:has-file={fileName}
    ondragover={handleDragOver}
    ondragleave={handleDragLeave}
    ondrop={handleDrop}
  >
    {#if fileName}
      <div class="file-info">
        <span class="file-name">{fileName}</span>
        <span class="entry-count">{previewCount?.toLocaleString()} entries</span>
        <button class="clear-button" onclick={clearFile}>Remove</button>
      </div>
    {:else}
      <input
        id="json-input"
        type="file"
        accept=".json"
        onchange={handleFileSelect}
        hidden
      />
      <label for="json-input" class="drop-label">
        <span class="drop-icon">↓</span>
        <span class="drop-text">Drop Extended History JSON or click to browse</span>
        <span class="drop-hint">
          Download from Spotify Privacy settings (takes ~30 days)
        </span>
      </label>
    {/if}
  </div>

  {#if error}
    <p class="error">{error}</p>
  {/if}

  {#if fileName && previewCount}
    <button class="upload-button" onclick={handleUpload}>
      Process {previewCount.toLocaleString()} entries
    </button>
  {/if}
</div>

<style>
  .json-upload {
    display: flex;
    flex-direction: column;
    gap: var(--space-4);
  }

  .drop-zone {
    border: 2px dashed var(--border-subtle);
    border-radius: var(--radius-lg);
    padding: var(--space-8);
    text-align: center;
    transition: all var(--duration-normal) var(--ease-water);
    cursor: pointer;
  }

  .drop-zone:hover,
  .drop-zone.dragging {
    border-color: var(--glow-teal);
    background: rgba(45, 212, 191, 0.05);
  }

  .drop-zone.has-file {
    border-style: solid;
    border-color: var(--glow-teal);
    background: rgba(45, 212, 191, 0.1);
  }

  .drop-label {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: var(--space-2);
    cursor: pointer;
  }

  .drop-icon {
    font-size: var(--text-3xl);
    color: var(--text-muted);
  }

  .drop-text {
    color: var(--text-secondary);
    font-size: var(--text-sm);
  }

  .drop-hint {
    color: var(--text-muted);
    font-size: var(--text-xs);
  }

  .file-info {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: var(--space-2);
  }

  .file-name {
    color: var(--text-primary);
    font-weight: 500;
  }

  .entry-count {
    color: var(--glow-teal);
    font-size: var(--text-sm);
  }

  .clear-button {
    padding: var(--space-1) var(--space-3);
    background: transparent;
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    color: var(--text-muted);
    font-size: var(--text-xs);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .clear-button:hover {
    border-color: var(--glow-coral);
    color: var(--glow-coral);
  }

  .error {
    color: var(--glow-coral);
    font-size: var(--text-sm);
  }

  .upload-button {
    padding: var(--space-3) var(--space-5);
    background: var(--glow-teal);
    border: none;
    border-radius: var(--radius-md);
    color: var(--void-0);
    font-weight: 500;
    cursor: pointer;
    transition: all var(--duration-normal) var(--ease-water);
  }

  .upload-button:hover {
    background: var(--glow-cyan);
    box-shadow: var(--shadow-glow-md) var(--glow-cyan);
  }
</style>
