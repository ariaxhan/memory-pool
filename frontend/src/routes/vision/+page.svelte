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
    exportCSV,
    resetVision,
    stopPolling
  } from '$lib/stores/vision';

  type Step = 'upload' | 'processing' | 'review' | 'synthesis';

  let step = $state<Step>('upload');
  let selectedFiles = $state<File[]>([]);
  let synthesizing = $state(false);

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
    step = 'synthesis';
  }

  async function handleExport() {
    if (!$currentJob) return;
    await exportCSV($currentJob.id);
  }

  function handleReset() {
    resetVision();
    selectedFiles = [];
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
      class:completed={step === 'review' || step === 'synthesis'}
      onclick={() => null}
      type="button"
      disabled
    >
      <span class="step-num">2</span>
      <span class="step-label">Process</span>
    </button>
    <div class="step-line" class:active={step === 'review' || step === 'synthesis'}></div>
    <button
      class="step"
      class:active={step === 'review'}
      class:completed={step === 'synthesis'}
      onclick={() => $isComplete ? goToStep('review') : null}
      type="button"
      disabled={!$isComplete}
    >
      <span class="step-num">3</span>
      <span class="step-label">Review</span>
    </button>
    <div class="step-line" class:active={step === 'synthesis'}></div>
    <button
      class="step"
      class:active={step === 'synthesis'}
      onclick={() => $hasSynthesis ? goToStep('synthesis') : null}
      type="button"
      disabled={!$hasSynthesis}
    >
      <span class="step-num">4</span>
      <span class="step-label">Synthesis</span>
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

          <div class="action-bar">
            <button
              class="synthesis-btn"
              onclick={handleRunSynthesis}
              disabled={synthesizing}
              type="button"
            >
              {#if synthesizing}
                Generating Synthesis...
              {:else}
                Generate Batch Synthesis
              {/if}
            </button>
            <button
              class="export-btn"
              onclick={handleExport}
              type="button"
            >
              Export CSV
            </button>
          </div>

          <div class="results-grid">
            {#each $currentJob.results as result}
              <ImageResultCard {result} />
            {/each}
          </div>
        {/if}
      </div>

    {:else if step === 'synthesis'}
      <div class="synthesis-step">
        {#if $currentJob?.batch_synthesis}
          <BatchSynthesisReport synthesis={$currentJob.batch_synthesis} />

          <div class="action-bar final-actions">
            <button
              class="back-btn"
              onclick={() => goToStep('review')}
              type="button"
            >
              Back to Results
            </button>
            <button
              class="export-btn"
              onclick={handleExport}
              type="button"
            >
              Export CSV for Import
            </button>
          </div>

          <div class="import-instructions">
            <h4>Next Steps</h4>
            <ol>
              <li>Click "Export CSV for Import" to download the processed images as memory matter</li>
              <li>Go to the <a href="/import">Import page</a></li>
              <li>Upload the exported CSV file</li>
              <li>Review and import into your memory pool</li>
            </ol>
          </div>
        {/if}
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
  .synthesis-btn {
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
  .synthesis-btn:hover:not(:disabled) {
    background: var(--glow-teal);
    box-shadow: var(--shadow-glow-sm) var(--glow-teal);
  }

  .process-btn:disabled,
  .synthesis-btn:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  .export-btn,
  .back-btn {
    padding: var(--space-2) var(--space-4);
    background: var(--surface-2);
    border: 1px solid var(--border-visible);
    border-radius: var(--radius-md);
    color: var(--text-primary);
    font-size: var(--text-sm);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .export-btn:hover,
  .back-btn:hover {
    background: var(--surface-3);
    border-color: var(--glow-cyan);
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

  .synthesis-step {
    display: flex;
    flex-direction: column;
    gap: var(--space-6);
  }

  .final-actions {
    justify-content: flex-end;
  }

  .import-instructions {
    padding: var(--space-4);
    background: var(--surface-0);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
  }

  .import-instructions h4 {
    font-size: var(--text-sm);
    color: var(--text-primary);
    margin: 0 0 var(--space-3) 0;
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
  }

  .import-instructions ol {
    margin: 0;
    padding-left: var(--space-5);
    color: var(--text-secondary);
    font-size: var(--text-sm);
  }

  .import-instructions li {
    margin-bottom: var(--space-2);
  }

  .import-instructions a {
    color: var(--glow-cyan);
    text-decoration: none;
  }

  .import-instructions a:hover {
    text-decoration: underline;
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
