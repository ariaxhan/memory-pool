<script lang="ts">
  let {
    onFilesSelected,
    maxFiles = 100,
    disabled = false
  }: {
    onFilesSelected: (files: File[]) => void;
    maxFiles?: number;
    disabled?: boolean;
  } = $props();

  let isDragging = $state(false);
  let selectedFiles = $state<File[]>([]);

  const acceptedTypes = [
    'image/jpeg',
    'image/png',
    'image/heic',
    'image/heif',
    'image/webp'
  ];

  const acceptedExtensions = ['.jpg', '.jpeg', '.png', '.heic', '.heif', '.webp'];

  function isValidImage(file: File): boolean {
    const ext = '.' + file.name.split('.').pop()?.toLowerCase();
    return acceptedTypes.includes(file.type) || acceptedExtensions.includes(ext);
  }

  function handleDragOver(e: DragEvent) {
    e.preventDefault();
    if (!disabled) {
      isDragging = true;
    }
  }

  function handleDragLeave() {
    isDragging = false;
  }

  function handleDrop(e: DragEvent) {
    e.preventDefault();
    isDragging = false;

    if (disabled) return;

    const items = e.dataTransfer?.items;
    if (items) {
      const files: File[] = [];
      for (let i = 0; i < items.length; i++) {
        const item = items[i];
        if (item.kind === 'file') {
          const file = item.getAsFile();
          if (file && isValidImage(file)) {
            files.push(file);
          }
        }
      }
      if (files.length > 0) {
        processFiles(files);
      }
    }
  }

  function handleFileSelect(e: Event) {
    const input = e.target as HTMLInputElement;
    const files = input.files;
    if (files && files.length > 0) {
      processFiles(Array.from(files));
    }
    // Reset input so same files can be selected again
    input.value = '';
  }

  function handleFolderSelect(e: Event) {
    const input = e.target as HTMLInputElement;
    const files = input.files;
    if (files && files.length > 0) {
      const imageFiles = Array.from(files).filter(isValidImage);
      if (imageFiles.length > 0) {
        processFiles(imageFiles);
      }
    }
    input.value = '';
  }

  function processFiles(files: File[]) {
    const limitedFiles = files.slice(0, maxFiles);
    selectedFiles = limitedFiles;
    onFilesSelected(limitedFiles);
  }

  function clearSelection() {
    selectedFiles = [];
  }

  function formatFileSize(bytes: number): string {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
  }

  const totalSize = $derived(
    selectedFiles.reduce((sum, file) => sum + file.size, 0)
  );
</script>

<div class="upload-container">
  <div
    class="drop-zone"
    class:dragging={isDragging}
    class:disabled={disabled}
    class:has-files={selectedFiles.length > 0}
    ondragover={handleDragOver}
    ondragleave={handleDragLeave}
    ondrop={handleDrop}
    role="button"
    tabindex="0"
  >
    {#if selectedFiles.length > 0}
      <div class="selected-preview">
        <div class="preview-icon">+</div>
        <p class="preview-count">{selectedFiles.length} images selected</p>
        <p class="preview-size">{formatFileSize(totalSize)} total</p>
        <button class="clear-btn" onclick={clearSelection} type="button">
          Clear selection
        </button>
      </div>
    {:else}
      <div class="drop-content">
        <div class="drop-icon">[img]</div>
        <p class="drop-text">Drop images here</p>
        <p class="drop-subtext">or use the buttons below</p>
      </div>
    {/if}
  </div>

  <div class="button-row">
    <label class="upload-btn" class:disabled={disabled}>
      <input
        type="file"
        accept={acceptedExtensions.join(',')}
        multiple
        onchange={handleFileSelect}
        disabled={disabled}
      />
      Select Images
    </label>

    <label class="upload-btn folder-btn" class:disabled={disabled}>
      <input
        type="file"
        webkitdirectory
        onchange={handleFolderSelect}
        disabled={disabled}
      />
      Select Folder
    </label>
  </div>

  <div class="instructions">
    <h4>How to use:</h4>
    <ol>
      <li><strong>Select Images:</strong> Choose individual image files (jpg, png, heic, webp)</li>
      <li><strong>Select Folder:</strong> Choose an entire folder to process all images inside</li>
      <li><strong>Drag and Drop:</strong> Drag images or folders directly onto the drop zone</li>
    </ol>
    <p class="note">
      Supported formats: JPEG, PNG, HEIC (iPhone), WebP
      <br />
      Maximum {maxFiles} images per batch
    </p>
  </div>
</div>

<style>
  .upload-container {
    display: flex;
    flex-direction: column;
    gap: var(--space-4);
  }

  .drop-zone {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    min-height: 200px;
    padding: var(--space-8);
    background: var(--surface-1);
    border: 2px dashed var(--border-visible);
    border-radius: var(--radius-lg);
    transition: all var(--duration-normal) var(--ease-water);
    cursor: pointer;
  }

  .drop-zone.dragging {
    border-color: var(--glow-cyan);
    background: rgba(92, 207, 230, 0.05);
    box-shadow: var(--shadow-glow-md) var(--glow-cyan);
  }

  .drop-zone.has-files {
    border-color: var(--glow-teal);
    background: rgba(65, 181, 160, 0.05);
  }

  .drop-zone.disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  .drop-content {
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
  }

  .drop-icon {
    font-size: 48px;
    color: var(--text-ghost);
    margin-bottom: var(--space-4);
    font-family: var(--font-mono);
  }

  .drop-text {
    font-size: var(--text-lg);
    color: var(--text-secondary);
    margin-bottom: var(--space-2);
  }

  .drop-subtext {
    font-size: var(--text-sm);
    color: var(--text-muted);
  }

  .selected-preview {
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
  }

  .preview-icon {
    font-size: 48px;
    color: var(--glow-teal);
    margin-bottom: var(--space-4);
  }

  .preview-count {
    font-size: var(--text-lg);
    color: var(--glow-teal);
    margin-bottom: var(--space-1);
  }

  .preview-size {
    font-size: var(--text-sm);
    color: var(--text-muted);
    margin-bottom: var(--space-4);
  }

  .clear-btn {
    padding: var(--space-2) var(--space-4);
    background: transparent;
    border: 1px solid var(--border-visible);
    border-radius: var(--radius-md);
    color: var(--text-secondary);
    font-size: var(--text-sm);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .clear-btn:hover {
    background: var(--surface-2);
    border-color: var(--glow-coral);
    color: var(--glow-coral);
  }

  .button-row {
    display: flex;
    gap: var(--space-3);
    justify-content: center;
  }

  .upload-btn {
    display: inline-flex;
    align-items: center;
    padding: var(--space-3) var(--space-5);
    background: var(--glow-cyan);
    border: none;
    border-radius: var(--radius-md);
    color: var(--void-0);
    font-size: var(--text-sm);
    font-weight: 500;
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .upload-btn:hover:not(.disabled) {
    background: var(--glow-teal);
    box-shadow: var(--shadow-glow-sm) var(--glow-teal);
  }

  .upload-btn.folder-btn {
    background: var(--surface-2);
    border: 1px solid var(--border-visible);
    color: var(--text-primary);
  }

  .upload-btn.folder-btn:hover:not(.disabled) {
    background: var(--surface-3);
    border-color: var(--glow-cyan);
  }

  .upload-btn.disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  .upload-btn input {
    display: none;
  }

  .instructions {
    padding: var(--space-4);
    background: var(--surface-0);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    font-size: var(--text-sm);
  }

  .instructions h4 {
    color: var(--text-primary);
    margin-bottom: var(--space-2);
    font-size: var(--text-sm);
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
  }

  .instructions ol {
    margin: 0;
    padding-left: var(--space-5);
    color: var(--text-secondary);
  }

  .instructions li {
    margin-bottom: var(--space-2);
  }

  .instructions strong {
    color: var(--text-primary);
  }

  .note {
    margin-top: var(--space-3);
    padding-top: var(--space-3);
    border-top: 1px solid var(--border-subtle);
    color: var(--text-muted);
    font-size: var(--text-xs);
  }
</style>
