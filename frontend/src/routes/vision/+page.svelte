<script lang="ts">
  import { onMount, onDestroy } from 'svelte';
  import ImageDropZone from '$lib/components/vision/ImageDropZone.svelte';
  import ProcessingProgress from '$lib/components/vision/ProcessingProgress.svelte';
  import ImageResultCard from '$lib/components/vision/ImageResultCard.svelte';
  import BatchSynthesisReport from '$lib/components/vision/BatchSynthesisReport.svelte';
  import {
    currentJob,
    visionLoading,
    visionError,
    capabilities,
    isProcessing,
    isComplete,
    hasSynthesis,
    uploadImages,
    fetchCapabilities,
    runBatchSynthesis,
    saveToPool,
    resetVision,
    stopPolling,
    type SaveResult
  } from '$lib/stores/vision';

  type Step = 'upload' | 'processing' | 'review' | 'done';

  let step = $state<Step>('upload');
  let selectedFiles = $state<File[]>([]);
  let synthesizing = $state(false);
  let saving = $state(false);
  let saveResult = $state<SaveResult | null>(null);

  onMount(() => {
    fetchCapabilities();
  });

  onDestroy(() => {
    stopPolling();
  });

  // Watch for job completion to advance step
  $effect(() => {
    if ($isComplete && step === 'processing') {
      step = 'review';
    }
  });

  function handleFilesSelected(files: File[]) {
    selectedFiles = files;
  }

  async function handleStartProcessing() {
    if (selectedFiles.length === 0) return;

    const jobId = await uploadImages(selectedFiles);
    if (jobId) {
      step = 'processing';
    }
  }

  async function handleRunSynthesis() {
    if (!$currentJob) return;

    synthesizing = true;
    await runBatchSynthesis($currentJob.id);
    synthesizing = false;
  }

  async function handleSaveToPool() {
    if (!$currentJob) return;

    saving = true;
    const result = await saveToPool($currentJob.id);
    saving = false;

    if (result) {
      saveResult = result;
      step = 'done';
    }
  }

  function handleReset() {
    resetVision();
    selectedFiles = [];
    saveResult = null;
    step = 'upload';
  }

  function goToStep(newStep: Step) {
    step = newStep;
  }
</script>

<div class="vision-page animate-fade-in">
  <header class="page-header">
    <div class="header-content">
      <h1>Visual Memory Synthesizer</h1>
      <p class="subtitle">Transform images into queryable memory matter</p>
    </div>
    {#if step !== 'upload'}
      <button class="reset-btn" onclick={handleReset} type="button">
        Start Over
      </button>
    {/if}
  </header>

  {#if $visionError}
    <div class="error-message">
      <strong>Error:</strong> {$visionError}
    </div>
  {/if}

  {#if $capabilities && !$capabilities.ready}
    <div class="warning-message">
      <h4>Setup Required</h4>
      {#if !$capabilities.vision_model_available}
        <p>
          Vision model not found. Install it with:
          <code>ollama pull llama3.2-vision</code>
        </p>
      {/if}
      {#if !$capabilities.pil_available}
        <p>
          Image processing library not found. Install with:
          <code>pip install Pillow pillow-heif</code>
        </p>
      {/if}
    </div>
  {/if}

  <div class="step-indicator">
    <button
      class="step"
      class:active={step === 'upload'}
      class:completed={step !== 'upload'}
      onclick={() => step === 'upload' ? null : null}
      type="button"
      disabled={$isProcessing}
    >
      <span class="step-num">1</span>
      <span class="step-label">Upload</span>
    </button>
    <div class="step-line" class:active={step !== 'upload'}></div>
    <button
      class="step"
      class:active={step === 'processing'}
      class:completed={step === 'review' || step === 'done'}
      onclick={() => null}
      type="button"
      disabled
    >
      <span class="step-num">2</span>
      <span class="step-label">Process</span>
    </button>
    <div class="step-line" class:active={step === 'review' || step === 'done'}></div>
    <button
      class="step"
      class:active={step === 'review'}
      class:completed={step === 'done'}
      onclick={() => $isComplete ? goToStep('review') : null}
      type="button"
      disabled={!$isComplete}
    >
      <span class="step-num">3</span>
      <span class="step-label">Review</span>
    </button>
    <div class="step-line" class:active={step === 'done'}></div>
    <button
      class="step"
      class:active={step === 'done'}
      onclick={() => null}
      type="button"
      disabled={!saveResult}
    >
      <span class="step-num">4</span>
      <span class="step-label">Done</span>
    </button>
  </div>

  <div class="step-content">
    {#if step === 'upload'}
      <div class="upload-step">
        <ImageDropZone
          onFilesSelected={handleFilesSelected}
          disabled={$visionLoading || Boolean($capabilities && $capabilities.ready === false)}
        />

        {#if selectedFiles.length > 0}
          <div class="action-bar">
            <p class="selection-summary">
              {selectedFiles.length} images ready for processing
            </p>
            <button
              class="process-btn"
              onclick={handleStartProcessing}
              disabled={$visionLoading || ($capabilities && $capabilities.ready === false)}
              type="button"
            >
              {#if $visionLoading}
                Uploading...
              {:else}
                Process Images
              {/if}
            </button>
          </div>
        {/if}
      </div>

    {:else if step === 'processing'}
      {#if $currentJob}
        <ProcessingProgress job={$currentJob} />
      {/if}

    {:else if step === 'review'}
      <div class="review-step">
        {#if $currentJob}
          <div class="review-header">
            <h2>Processed Results</h2>
            <p class="result-count">
              {$currentJob.results.length} images analyzed
              {#if $currentJob.errors.length > 0}
                <span class="error-count">({$currentJob.errors.length} failed)</span>
              {/if}
            </p>
          </div>

          {#if $hasSynthesis && $currentJob.batch_synthesis}
            <BatchSynthesisReport synthesis={$currentJob.batch_synthesis} />
          {/if}

          <div class="action-bar">
            {#if !$hasSynthesis}
              <button
                class="synthesis-btn secondary"
                onclick={handleRunSynthesis}
                disabled={synthesizing}
                type="button"
              >
                {#if synthesizing}
                  Generating Synthesis...
                {:else}
                  Generate Synthesis (optional)
                {/if}
              </button>
            {/if}
            <button
              class="save-btn"
              onclick={handleSaveToPool}
              disabled={saving || $currentJob.results.length === 0}
              type="button"
            >
              {#if saving}
                Saving to Pool...
              {:else}
                Save to Pool ({$currentJob.results.length} entries)
              {/if}
            </button>
          </div>

          <div class="results-grid">
            {#each $currentJob.results as result}
              <ImageResultCard {result} />
            {/each}
          </div>
        {/if}
      </div>

    {:else if step === 'done'}
      <div class="done-section">
        <div class="success-icon">+</div>
        <h2>Images Saved to Pool</h2>

        {#if saveResult}
          {#if saveResult.savedIds.length > 0}
            <div class="saved-summary">
              <p>Created {saveResult.savedCount} memory entries:</p>
              <div class="saved-ids">
                {#each saveResult.savedIds as id}
                  <span class="saved-id">{id}</span>
                {/each}
              </div>
            </div>
          {/if}

          {#if saveResult.errors.length > 0}
            <div class="save-errors">
              <p>Failed to save {saveResult.errors.length} images:</p>
              {#each saveResult.errors as err}
                <div class="save-error">{err.filename}: {err.error}</div>
              {/each}
            </div>
          {/if}
        {/if}

        <div class="done-actions">
          <button class="btn-primary" onclick={handleReset} type="button">
            Process More Images
          </button>
          <a href="/matter" class="btn-secondary">
            View Matter
          </a>
        </div>
      </div>
    {/if}
  </div>
</div>

<style>
  .vision-page {
    max-width: 1200px;
    margin: 0 auto;
  }

  .page-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: var(--space-6);
    flex-wrap: wrap;
    gap: var(--space-4);
  }

  .header-content h1 {
    font-size: var(--text-2xl);
    color: var(--text-primary);
    margin: 0 0 var(--space-2) 0;
  }

  .subtitle {
    font-size: var(--text-sm);
    color: var(--text-muted);
    margin: 0;
  }

  .reset-btn {
    padding: var(--space-2) var(--space-4);
    background: transparent;
    border: 1px solid var(--border-visible);
    border-radius: var(--radius-md);
    color: var(--text-secondary);
    font-size: var(--text-sm);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .reset-btn:hover {
    background: var(--surface-2);
    border-color: var(--glow-coral);
    color: var(--glow-coral);
  }

  .error-message {
    padding: var(--space-4);
    background: rgba(232, 90, 90, 0.1);
    border: 1px solid var(--glow-coral);
    border-radius: var(--radius-md);
    color: var(--glow-coral);
    margin-bottom: var(--space-6);
    font-size: var(--text-sm);
  }

  .warning-message {
    padding: var(--space-4);
    background: rgba(255, 183, 77, 0.1);
    border: 1px solid var(--glow-amber);
    border-radius: var(--radius-md);
    margin-bottom: var(--space-6);
  }

  .warning-message h4 {
    color: var(--glow-amber);
    margin: 0 0 var(--space-2) 0;
    font-size: var(--text-sm);
  }

  .warning-message p {
    color: var(--text-secondary);
    margin: 0 0 var(--space-2) 0;
    font-size: var(--text-sm);
  }

  .warning-message p:last-child {
    margin-bottom: 0;
  }

  .warning-message code {
    background: var(--surface-0);
    padding: var(--space-1) var(--space-2);
    border-radius: var(--radius-sm);
    font-family: var(--font-mono);
    color: var(--glow-amber);
  }

  .step-indicator {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: var(--space-2);
    margin-bottom: var(--space-8);
    flex-wrap: wrap;
  }

  .step {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    padding: var(--space-2) var(--space-3);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-muted);
    font-size: var(--text-sm);
    cursor: default;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .step:not(:disabled) {
    cursor: pointer;
  }

  .step:not(:disabled):hover {
    background: var(--surface-2);
  }

  .step.active {
    background: var(--glow-cyan);
    border-color: var(--glow-cyan);
    color: var(--void-0);
  }

  .step.completed {
    border-color: var(--glow-teal);
    color: var(--glow-teal);
  }

  .step-num {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 24px;
    height: 24px;
    background: var(--surface-0);
    border-radius: 50%;
    font-weight: 600;
    font-size: var(--text-xs);
  }

  .step.active .step-num {
    background: var(--void-0);
    color: var(--glow-cyan);
  }

  .step.completed .step-num {
    background: rgba(65, 181, 160, 0.2);
    color: var(--glow-teal);
  }

  .step-line {
    width: 40px;
    height: 2px;
    background: var(--border-subtle);
    transition: background var(--duration-fast) var(--ease-water);
  }

  .step-line.active {
    background: var(--glow-teal);
  }

  .step-content {
    min-height: 400px;
  }

  .upload-step {
    display: flex;
    flex-direction: column;
    gap: var(--space-4);
  }

  .action-bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: var(--space-4);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    flex-wrap: wrap;
    gap: var(--space-3);
  }

  .selection-summary {
    font-size: var(--text-sm);
    color: var(--glow-teal);
    margin: 0;
  }

  .process-btn,
  .save-btn {
    padding: var(--space-3) var(--space-6);
    background: var(--glow-cyan);
    border: none;
    border-radius: var(--radius-md);
    color: var(--void-0);
    font-size: var(--text-sm);
    font-weight: 500;
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .process-btn:hover:not(:disabled),
  .save-btn:hover:not(:disabled) {
    background: var(--glow-teal);
    box-shadow: var(--shadow-glow-sm) var(--glow-teal);
  }

  .process-btn:disabled,
  .save-btn:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  .synthesis-btn {
    padding: var(--space-2) var(--space-4);
    background: var(--surface-2);
    border: 1px solid var(--border-visible);
    border-radius: var(--radius-md);
    color: var(--text-secondary);
    font-size: var(--text-sm);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .synthesis-btn:hover:not(:disabled) {
    background: var(--surface-3);
    border-color: var(--glow-violet);
    color: var(--glow-violet);
  }

  .synthesis-btn:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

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

  .btn-secondary {
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    color: var(--text-secondary);
  }

  .btn-secondary:hover {
    background: var(--surface-2);
    color: var(--text-primary);
  }

  .review-step {
    display: flex;
    flex-direction: column;
    gap: var(--space-6);
  }

  .review-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: var(--space-2);
  }

  .review-header h2 {
    font-size: var(--text-lg);
    color: var(--text-primary);
    margin: 0;
  }

  .result-count {
    font-size: var(--text-sm);
    color: var(--text-secondary);
    margin: 0;
  }

  .error-count {
    color: var(--glow-coral);
  }

  .results-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
    gap: var(--space-4);
  }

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

  @media (max-width: 768px) {
    .step-indicator {
      flex-direction: column;
    }

    .step-line {
      width: 2px;
      height: 20px;
    }

    .results-grid {
      grid-template-columns: 1fr;
    }
  }
</style>
