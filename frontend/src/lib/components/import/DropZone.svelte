<script lang="ts">
  let {
    onFileLoad,
    showSuccess = false
  }: {
    onFileLoad: (content: string) => void;
    showSuccess?: boolean;
  } = $props();

  let isDragging = $state(false);
  let pasteContent = $state('');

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

    const file = e.dataTransfer?.files[0];
    if (file && file.name.endsWith('.csv')) {
      readFile(file);
    }
  }

  function handleFileSelect(e: Event) {
    const input = e.target as HTMLInputElement;
    const file = input.files?.[0];
    if (file) {
      readFile(file);
    }
  }

  function readFile(file: File) {
    const reader = new FileReader();
    reader.onload = (e) => {
      const content = e.target?.result as string;
      if (content) {
        onFileLoad(content);
      }
    };
    reader.readAsText(file);
  }

  function handlePaste() {
    if (pasteContent.trim()) {
      onFileLoad(pasteContent);
      pasteContent = '';
    }
  }
</script>

<div
  class="drop-zone"
  class:dragging={isDragging}
  class:success={showSuccess}
  ondragover={handleDragOver}
  ondragleave={handleDragLeave}
  ondrop={handleDrop}
  role="button"
  tabindex="0"
>
  {#if showSuccess}
    <div class="success-content">
      <div class="success-ripple"></div>
      <span class="success-icon">✓</span>
      <p>Successfully imported</p>
    </div>
  {:else}
    <div class="drop-content">
      <div class="drop-icon">↓</div>
      <p class="drop-text">Drop a CSV file here</p>
      <span class="drop-or">or</span>

      <label class="file-input-label">
        <input
          type="file"
          accept=".csv"
          onchange={handleFileSelect}
        />
        Browse files
      </label>
    </div>
  {/if}
</div>

<div class="paste-section">
  <p class="paste-label">Or paste CSV content directly:</p>
  <textarea
    class="paste-area"
    placeholder="timestamp_actual,source_type,raw,layers,tags,toxicity,nutrient_density
2024-12-15,journal,&quot;Memory content here&quot;,work|self,tag1,3,4"
    bind:value={pasteContent}
    rows="5"
  ></textarea>
  {#if pasteContent.trim()}
    <button class="paste-button" onclick={handlePaste}>
      Parse CSV
    </button>
  {/if}
</div>

<style>
  .drop-zone {
    position: relative;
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
    overflow: hidden;
  }

  .drop-zone.dragging {
    border-color: var(--glow-cyan);
    background: rgba(92, 207, 230, 0.05);
    box-shadow: var(--shadow-glow-md) var(--glow-cyan);
  }

  .drop-zone.success {
    border-color: var(--glow-teal);
    background: rgba(65, 181, 160, 0.05);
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
    animation: float 3s var(--ease-water) infinite;
  }

  @keyframes float {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-5px); }
  }

  .drop-text {
    font-size: var(--text-lg);
    color: var(--text-secondary);
    margin-bottom: var(--space-2);
  }

  .drop-or {
    font-size: var(--text-sm);
    color: var(--text-muted);
    margin: var(--space-3) 0;
  }

  .file-input-label {
    padding: var(--space-2) var(--space-4);
    background: var(--surface-2);
    border: 1px solid var(--border-visible);
    border-radius: var(--radius-md);
    color: var(--text-primary);
    font-size: var(--text-sm);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .file-input-label:hover {
    background: var(--surface-3);
    border-color: var(--glow-cyan);
  }

  .file-input-label input {
    display: none;
  }

  .success-content {
    display: flex;
    flex-direction: column;
    align-items: center;
  }

  .success-ripple {
    position: absolute;
    width: 100%;
    height: 100%;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(65, 181, 160, 0.2), transparent);
    animation: ripple 1s var(--ease-out);
  }

  .success-icon {
    font-size: 48px;
    color: var(--glow-teal);
    margin-bottom: var(--space-4);
    text-shadow: var(--shadow-glow-md) var(--glow-teal);
  }

  .success-content p {
    color: var(--glow-teal);
    font-size: var(--text-lg);
  }

  .paste-section {
    margin-top: var(--space-6);
  }

  .paste-label {
    font-size: var(--text-sm);
    color: var(--text-secondary);
    margin-bottom: var(--space-2);
  }

  .paste-area {
    width: 100%;
    padding: var(--space-3);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-primary);
    font-family: var(--font-mono);
    font-size: var(--text-sm);
    resize: vertical;
  }

  .paste-area:focus {
    outline: none;
    border-color: var(--glow-cyan);
  }

  .paste-area::placeholder {
    color: var(--text-ghost);
  }

  .paste-button {
    margin-top: var(--space-2);
    padding: var(--space-2) var(--space-4);
    background: var(--glow-teal);
    border: none;
    border-radius: var(--radius-md);
    color: var(--void-0);
    font-size: var(--text-sm);
    font-weight: 500;
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .paste-button:hover {
    background: var(--glow-cyan);
    box-shadow: var(--shadow-glow-sm) var(--glow-cyan);
  }
</style>
