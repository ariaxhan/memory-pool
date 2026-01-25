<script lang="ts">
  import { llm, getStatusText, getStatusColor } from '$lib/llm';

  // Reactive derivations from the llm state (Svelte 5 runes-based object)
  // Access properties directly - they're reactive via $state in state.svelte.ts
  let status = $derived(llm.status);
  let error = $derived(llm.error);
  let progress = $derived(llm.downloadProgress);
  let isSupported = $derived(llm.webgpuSupported !== false);

  let statusText = $derived(getStatusText(status));
  let statusColor = $derived(getStatusColor(status));

  let isDownloading = $derived(status === 'downloading');
  let isLoading = $derived(status === 'loading');
  let isReady = $derived(status === 'ready');
  let isError = $derived(status === 'error');
  let isUnsupported = $derived(status === 'unsupported');
  let isGenerating = $derived(status === 'generating');
  let isIdle = $derived(status === 'idle');

  // Show expanded view when downloading or in error/unsupported state
  let isExpanded = $derived(isDownloading || isError || isUnsupported);

  // Not currently used but available for future enhancements
  let _downloadText = $derived(`${progress}%`);
</script>

{#if !isIdle}
  <div
    class="llm-status"
    class:expanded={isExpanded}
    class:ready={isReady}
    class:downloading={isDownloading}
    class:loading={isLoading}
    class:generating={isGenerating}
    class:error={isError}
    class:unsupported={isUnsupported}
    style="--status-color: {statusColor}"
  >
    <!-- Badge view (compact) -->
    {#if !isExpanded}
      <div class="badge">
        <div class="status-dot" class:pulse={isLoading || isGenerating}></div>
        <span class="status-label">{statusText}</span>
      </div>
    {:else}
      <!-- Expanded view -->
      <div class="expanded-content">
        <div class="header">
          <div class="status-indicator">
            <div class="status-dot" class:pulse={isDownloading}></div>
            <span class="status-label">{statusText}</span>
          </div>
        </div>

        {#if isDownloading}
          <div class="progress-section">
            <div class="progress-bar">
              <div
                class="progress-fill"
                style="width: {progress}%"
              ></div>
            </div>
            <div class="progress-info">
              <span class="progress-text">Downloading model...</span>
              <span class="progress-percent">{progress}%</span>
            </div>
          </div>
        {/if}

        {#if isUnsupported}
          <div class="warning-message">
            WebGPU not available. Local LLM features require a browser with WebGPU support (Chrome 113+, Edge 113+).
          </div>
        {/if}

        {#if isError && error}
          <div class="error-message">
            {error}
          </div>
        {/if}
      </div>
    {/if}
  </div>
{/if}

<style>
  .llm-status {
    font-family: var(--font-sans);
    transition: all var(--duration-normal) var(--ease-water);
  }

  /* Badge (Compact) View */
  .badge {
    display: inline-flex;
    align-items: center;
    gap: var(--space-2);
    padding: var(--space-1) var(--space-3);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-lg);
    font-size: var(--text-xs);
    color: var(--text-secondary);
    transition: all var(--duration-fast) var(--ease-water);
  }

  .llm-status.ready .badge {
    border-color: color-mix(in srgb, var(--status-color) 30%, transparent);
  }

  .llm-status.ready .badge:hover {
    background: var(--surface-2);
    border-color: color-mix(in srgb, var(--status-color) 50%, transparent);
  }

  .status-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: var(--status-color);
    flex-shrink: 0;
  }

  .status-dot.pulse {
    animation: dot-pulse var(--duration-pulse) var(--ease-water) infinite;
  }

  @keyframes dot-pulse {
    0%, 100% {
      opacity: 1;
      transform: scale(1);
    }
    50% {
      opacity: 0.5;
      transform: scale(1.2);
    }
  }

  .status-label {
    color: var(--status-color);
    font-weight: 500;
    letter-spacing: var(--tracking-wide);
    text-transform: uppercase;
  }

  /* Expanded View */
  .llm-status.expanded {
    width: 100%;
    max-width: 320px;
  }

  .expanded-content {
    padding: var(--space-4);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    display: flex;
    flex-direction: column;
    gap: var(--space-3);
  }

  .llm-status.downloading .expanded-content {
    border-color: color-mix(in srgb, var(--glow-cyan) 30%, transparent);
  }

  .llm-status.error .expanded-content,
  .llm-status.unsupported .expanded-content {
    border-color: color-mix(in srgb, var(--glow-coral) 30%, transparent);
  }

  .header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  .status-indicator {
    display: flex;
    align-items: center;
    gap: var(--space-2);
  }

  .expanded-content .status-label {
    font-size: var(--text-sm);
  }

  /* Progress Bar */
  .progress-section {
    display: flex;
    flex-direction: column;
    gap: var(--space-2);
  }

  .progress-bar {
    height: 4px;
    background: var(--void-3);
    border-radius: 2px;
    overflow: hidden;
  }

  .progress-fill {
    height: 100%;
    background: linear-gradient(90deg, var(--glow-teal), var(--glow-cyan));
    border-radius: 2px;
    transition: width var(--duration-fast) var(--ease-water);
  }

  .progress-info {
    display: flex;
    justify-content: space-between;
    font-size: var(--text-xs);
    font-family: var(--font-mono);
  }

  .progress-text {
    color: var(--text-muted);
  }

  .progress-percent {
    color: var(--glow-cyan);
    font-weight: 500;
  }

  /* Messages */
  .warning-message,
  .error-message {
    padding: var(--space-3);
    border-radius: var(--radius-sm);
    font-size: var(--text-xs);
    line-height: var(--leading-relaxed);
  }

  .warning-message {
    background: rgba(251, 191, 36, 0.08);
    border: 1px solid color-mix(in srgb, var(--glow-amber) 30%, transparent);
    color: var(--glow-amber);
  }

  .error-message {
    background: rgba(232, 90, 90, 0.08);
    border: 1px solid color-mix(in srgb, var(--glow-coral) 30%, transparent);
    color: var(--glow-coral);
  }

  /* State-specific styling */
  .llm-status.generating .status-dot {
    animation: generating-pulse 0.8s var(--ease-water) infinite;
  }

  @keyframes generating-pulse {
    0%, 100% {
      opacity: 1;
      box-shadow: 0 0 4px var(--glow-violet);
    }
    50% {
      opacity: 0.6;
      box-shadow: 0 0 8px var(--glow-violet);
    }
  }
</style>
