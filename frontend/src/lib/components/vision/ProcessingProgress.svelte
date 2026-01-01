<script lang="ts">
  import type { VisionJob } from '$lib/stores/vision';

  let {
    job
  }: {
    job: VisionJob;
  } = $props();

  const progress = $derived(
    job.total_images > 0
      ? Math.round((job.processed / job.total_images) * 100)
      : 0
  );

  const statusText = $derived(() => {
    switch (job.status) {
      case 'pending':
        return 'Preparing to process...';
      case 'processing':
        return job.current_image
          ? `Analyzing: ${job.current_image}`
          : 'Processing images...';
      case 'complete':
        return 'Processing complete';
      case 'error':
        return 'Processing failed';
      default:
        return 'Unknown status';
    }
  });

  const isActive = $derived(
    job.status === 'pending' || job.status === 'processing'
  );
</script>

<div class="progress-container">
  <div class="progress-header">
    <h3>Processing Images</h3>
    <span class="progress-percent">{progress}%</span>
  </div>

  <div class="progress-bar-container">
    <div
      class="progress-bar"
      class:active={isActive}
      class:complete={job.status === 'complete'}
      class:error={job.status === 'error'}
      style="width: {progress}%"
    ></div>
  </div>

  <div class="progress-stats">
    <span class="processed">
      {job.processed} / {job.total_images} images
    </span>
    {#if job.errors.length > 0}
      <span class="errors">
        {job.errors.length} failed
      </span>
    {/if}
  </div>

  <p class="status-text" class:active={isActive}>
    {statusText()}
  </p>

  {#if isActive}
    <div class="processing-indicator">
      <span class="dot"></span>
      <span class="dot"></span>
      <span class="dot"></span>
    </div>
  {/if}

  {#if job.errors.length > 0}
    <div class="errors-list">
      <h4>Errors:</h4>
      <ul>
        {#each job.errors as error}
          <li>
            <span class="error-file">{error.filename}</span>
            <span class="error-msg">{error.error}</span>
          </li>
        {/each}
      </ul>
    </div>
  {/if}
</div>

<style>
  .progress-container {
    padding: var(--space-6);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-lg);
  }

  .progress-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: var(--space-4);
  }

  .progress-header h3 {
    font-size: var(--text-lg);
    color: var(--text-primary);
    margin: 0;
  }

  .progress-percent {
    font-size: var(--text-2xl);
    font-weight: 600;
    color: var(--glow-cyan);
    font-family: var(--font-mono);
  }

  .progress-bar-container {
    height: 8px;
    background: var(--surface-0);
    border-radius: var(--radius-sm);
    overflow: hidden;
    margin-bottom: var(--space-3);
  }

  .progress-bar {
    height: 100%;
    background: var(--glow-cyan);
    border-radius: var(--radius-sm);
    transition: width 0.3s var(--ease-water);
  }

  .progress-bar.active {
    animation: pulse 2s infinite;
  }

  .progress-bar.complete {
    background: var(--glow-teal);
  }

  .progress-bar.error {
    background: var(--glow-coral);
  }

  @keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.7; }
  }

  .progress-stats {
    display: flex;
    justify-content: space-between;
    font-size: var(--text-sm);
    color: var(--text-secondary);
    margin-bottom: var(--space-3);
  }

  .errors {
    color: var(--glow-coral);
  }

  .status-text {
    font-size: var(--text-sm);
    color: var(--text-muted);
    margin: 0;
    text-align: center;
    min-height: 1.5em;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .status-text.active {
    color: var(--glow-cyan);
  }

  .processing-indicator {
    display: flex;
    justify-content: center;
    gap: var(--space-2);
    margin-top: var(--space-4);
  }

  .dot {
    width: 8px;
    height: 8px;
    background: var(--glow-cyan);
    border-radius: 50%;
    animation: bounce 1.4s infinite ease-in-out both;
  }

  .dot:nth-child(1) { animation-delay: -0.32s; }
  .dot:nth-child(2) { animation-delay: -0.16s; }
  .dot:nth-child(3) { animation-delay: 0; }

  @keyframes bounce {
    0%, 80%, 100% {
      transform: scale(0);
    }
    40% {
      transform: scale(1);
    }
  }

  .errors-list {
    margin-top: var(--space-4);
    padding: var(--space-3);
    background: rgba(232, 90, 90, 0.1);
    border: 1px solid var(--glow-coral);
    border-radius: var(--radius-md);
  }

  .errors-list h4 {
    font-size: var(--text-sm);
    color: var(--glow-coral);
    margin: 0 0 var(--space-2) 0;
  }

  .errors-list ul {
    margin: 0;
    padding-left: var(--space-4);
    font-size: var(--text-xs);
  }

  .errors-list li {
    margin-bottom: var(--space-1);
  }

  .error-file {
    color: var(--text-primary);
    font-weight: 500;
  }

  .error-msg {
    color: var(--text-muted);
    display: block;
    margin-left: var(--space-2);
  }
</style>
