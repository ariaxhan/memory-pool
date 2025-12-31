<script lang="ts">
  import type { GuidedPrompt } from '$lib/stores/chat';

  interface Props {
    prompts: GuidedPrompt[];
    loading?: boolean;
    onselect: (promptKey: string, params: Record<string, string>) => void;
  }

  let { prompts, loading = false, onselect }: Props = $props();

  let selectedPrompt = $state<GuidedPrompt | null>(null);
  let paramValues = $state<Record<string, string>>({});

  function selectPrompt(prompt: GuidedPrompt) {
    if (prompt.params.length === 0) {
      // No params needed, run immediately
      onselect(prompt.key, {});
    } else {
      selectedPrompt = prompt;
      paramValues = {};
    }
  }

  function runSelectedPrompt() {
    if (selectedPrompt) {
      onselect(selectedPrompt.key, paramValues);
      selectedPrompt = null;
      paramValues = {};
    }
  }

  function cancelSelection() {
    selectedPrompt = null;
    paramValues = {};
  }

  let canRun = $derived(
    selectedPrompt && selectedPrompt.params.every(p => paramValues[p]?.trim())
  );
</script>

<div class="guided-prompts">
  <h3 class="section-title">Guided Prompts</h3>

  {#if selectedPrompt}
    <div class="param-form">
      <div class="param-header">
        <span class="prompt-label">{selectedPrompt.label}</span>
        <button type="button" class="cancel-btn" onclick={cancelSelection}>Cancel</button>
      </div>
      <p class="prompt-template">{selectedPrompt.template}</p>

      {#each selectedPrompt.params as param}
        <div class="param-field">
          <label for="param-{param}">{param}</label>
          <input
            id="param-{param}"
            type="text"
            bind:value={paramValues[param]}
            placeholder="Enter {param}..."
            disabled={loading}
          />
        </div>
      {/each}

      <button
        type="button"
        class="run-btn"
        onclick={runSelectedPrompt}
        disabled={loading || !canRun}
      >
        {loading ? 'Running...' : 'Run Prompt'}
      </button>
    </div>
  {:else}
    <div class="prompt-grid">
      {#each prompts as prompt}
        <button
          type="button"
          class="prompt-card"
          onclick={() => selectPrompt(prompt)}
          disabled={loading}
        >
          <span class="prompt-label">{prompt.label}</span>
          <span class="prompt-desc">{prompt.description}</span>
        </button>
      {/each}
    </div>
  {/if}
</div>

<style>
  .guided-prompts {
    padding: var(--space-4);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-lg);
  }

  .section-title {
    font-size: var(--text-sm);
    font-weight: 500;
    color: var(--text-secondary);
    margin: 0 0 var(--space-4) 0;
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
  }

  .prompt-grid {
    display: flex;
    flex-direction: column;
    gap: var(--space-2);
  }

  .prompt-card {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    padding: var(--space-3);
    background: var(--surface-0);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    cursor: pointer;
    text-align: left;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .prompt-card:hover:not(:disabled) {
    background: var(--surface-2);
    border-color: var(--glow-cyan);
  }

  .prompt-card:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  .prompt-label {
    font-size: var(--text-sm);
    font-weight: 500;
    color: var(--text-primary);
  }

  .prompt-desc {
    font-size: var(--text-xs);
    color: var(--text-muted);
    margin-top: var(--space-1);
  }

  .param-form {
    display: flex;
    flex-direction: column;
    gap: var(--space-3);
  }

  .param-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  .cancel-btn {
    padding: var(--space-1) var(--space-2);
    background: transparent;
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    color: var(--text-muted);
    font-size: var(--text-xs);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .cancel-btn:hover {
    border-color: var(--glow-coral);
    color: var(--glow-coral);
  }

  .prompt-template {
    font-size: var(--text-xs);
    color: var(--text-muted);
    font-style: italic;
    margin: 0;
    padding: var(--space-2);
    background: var(--surface-0);
    border-radius: var(--radius-sm);
  }

  .param-field {
    display: flex;
    flex-direction: column;
    gap: var(--space-1);
  }

  .param-field label {
    font-size: var(--text-xs);
    color: var(--text-secondary);
    text-transform: capitalize;
  }

  .param-field input {
    padding: var(--space-2) var(--space-3);
    background: var(--surface-0);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-primary);
    font-size: var(--text-sm);
  }

  .param-field input:focus {
    outline: none;
    border-color: var(--glow-cyan);
  }

  .param-field input::placeholder {
    color: var(--text-ghost);
  }

  .run-btn {
    padding: var(--space-2) var(--space-4);
    background: var(--glow-cyan);
    border: none;
    border-radius: var(--radius-md);
    color: var(--void-0);
    font-size: var(--text-sm);
    font-weight: 500;
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .run-btn:hover:not(:disabled) {
    background: var(--glow-teal);
  }

  .run-btn:disabled {
    opacity: 0.4;
    cursor: not-allowed;
  }
</style>
