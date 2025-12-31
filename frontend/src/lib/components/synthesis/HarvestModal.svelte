<script lang="ts">
  import { createSynthesis } from '$lib/stores/synthesis';
  import { clearMatterSelection } from '$lib/stores/matter';
  import { getSynthesisIcon, getSynthesisColor } from '$lib/utils/format';

  let {
    selectedIds,
    onClose,
    onSuccess
  }: {
    selectedIds: string[];
    onClose: () => void;
    onSuccess: () => void;
  } = $props();

  let step = $state(1);
  let isSubmitting = $state(false);
  let showBloom = $state(false);

  let formData = $state({
    type: 'medicine' as string,
    concentration: 3,
    label: '',
    description: '',
    application: ''
  });

  const synthesisTypes = [
    { value: 'medicine', label: 'Medicine', description: 'Healing insights, resolutions' },
    { value: 'material', label: 'Material', description: 'Building blocks for future work' },
    { value: 'fuel', label: 'Fuel', description: 'Motivational energy, drive' },
    { value: 'toxin', label: 'Toxin', description: 'Patterns to avoid, warnings' },
    { value: 'unknown', label: 'Unknown', description: 'Unclear significance (yet)' }
  ];

  async function handleSubmit() {
    if (!formData.label || !formData.description) return;

    isSubmitting = true;
    try {
      await createSynthesis({
        type: formData.type,
        derived_from: selectedIds.join(','),
        concentration: formData.concentration,
        label: formData.label,
        description: formData.description,
        application: formData.application
      });

      showBloom = true;
      clearMatterSelection();

      setTimeout(() => {
        onSuccess();
      }, 1500);
    } catch (error) {
      console.error('Harvest failed:', error);
      isSubmitting = false;
    }
  }

  function nextStep() {
    if (step < 3) step++;
  }

  function prevStep() {
    if (step > 1) step--;
  }
</script>

<div class="modal-backdrop" onclick={onClose}>
  <div class="modal" class:bloom={showBloom} onclick={(e) => e.stopPropagation()}>
    {#if showBloom}
      <div class="bloom-animation">
        <div class="bloom-circle"></div>
        <span class="bloom-icon">{getSynthesisIcon(formData.type)}</span>
        <h2>Harvested</h2>
        <p class="muted">{formData.label}</p>
      </div>
    {:else}
      <header class="modal-header">
        <h2>Harvest Synthesis</h2>
        <span class="source-count mono">
          From {selectedIds.length} matter
        </span>
        <button class="close-button" onclick={onClose}>✕</button>
      </header>

      <div class="modal-content">
        <!-- Step 1: Type selection -->
        {#if step === 1}
          <div class="step animate-fade-in">
            <h3>What type of synthesis?</h3>
            <div class="type-grid">
              {#each synthesisTypes as type}
                <button
                  class="type-option"
                  class:selected={formData.type === type.value}
                  onclick={() => formData.type = type.value}
                  style="--type-color: {getSynthesisColor(type.value)}"
                >
                  <span class="type-icon">{getSynthesisIcon(type.value)}</span>
                  <span class="type-label">{type.label}</span>
                  <span class="type-description">{type.description}</span>
                </button>
              {/each}
            </div>
          </div>
        {/if}

        <!-- Step 2: Details -->
        {#if step === 2}
          <div class="step animate-fade-in">
            <h3>Describe the synthesis</h3>

            <div class="field">
              <label for="label">Label</label>
              <input
                id="label"
                type="text"
                placeholder="Short name for this insight"
                bind:value={formData.label}
              />
            </div>

            <div class="field">
              <label for="description">Description</label>
              <textarea
                id="description"
                placeholder="What this actually is..."
                rows="3"
                bind:value={formData.description}
              ></textarea>
            </div>

            <div class="field">
              <label for="application">Application</label>
              <textarea
                id="application"
                placeholder="What it's FOR..."
                rows="2"
                bind:value={formData.application}
              ></textarea>
            </div>
          </div>
        {/if}

        <!-- Step 3: Concentration -->
        {#if step === 3}
          <div class="step animate-fade-in">
            <h3>Concentration (potency)</h3>

            <div class="concentration-selector">
              {#each [1, 2, 3, 4, 5] as level}
                <button
                  class="concentration-option"
                  class:selected={formData.concentration === level}
                  onclick={() => formData.concentration = level}
                  style="--intensity: {level / 5}"
                >
                  <span class="concentration-level">{level}</span>
                  <span class="concentration-bar"></span>
                </button>
              {/each}
            </div>

            <div class="summary">
              <h4>Summary</h4>
              <div class="summary-content surface p-4">
                <div class="summary-row">
                  <span class="summary-label">Type</span>
                  <span class="summary-value" style="color: {getSynthesisColor(formData.type)}">
                    {getSynthesisIcon(formData.type)} {formData.type}
                  </span>
                </div>
                <div class="summary-row">
                  <span class="summary-label">Label</span>
                  <span class="summary-value">{formData.label || '—'}</span>
                </div>
                <div class="summary-row">
                  <span class="summary-label">Sources</span>
                  <span class="summary-value mono">{selectedIds.length} matter entries</span>
                </div>
                <div class="summary-row">
                  <span class="summary-label">Concentration</span>
                  <span class="summary-value">{formData.concentration}/5</span>
                </div>
              </div>
            </div>
          </div>
        {/if}
      </div>

      <footer class="modal-footer">
        <div class="step-indicators">
          {#each [1, 2, 3] as s}
            <span class="step-dot" class:active={step >= s}></span>
          {/each}
        </div>

        <div class="footer-actions">
          {#if step > 1}
            <button class="back-button" onclick={prevStep}>Back</button>
          {/if}

          {#if step < 3}
            <button class="next-button" onclick={nextStep}>Continue</button>
          {:else}
            <button
              class="harvest-button"
              onclick={handleSubmit}
              disabled={!formData.label || !formData.description || isSubmitting}
            >
              {#if isSubmitting}
                Harvesting...
              {:else}
                Harvest
              {/if}
            </button>
          {/if}
        </div>
      </footer>
    {/if}
  </div>
</div>

<style>
  .modal-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.7);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 100;
    padding: var(--space-4);
  }

  .modal {
    width: 100%;
    max-width: 600px;
    max-height: 90vh;
    background: var(--void-1);
    border: 1px solid var(--border-visible);
    border-radius: var(--radius-lg);
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }

  .modal.bloom {
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 400px;
  }

  .bloom-animation {
    text-align: center;
    animation: bloom 1s var(--ease-out);
  }

  @keyframes bloom {
    0% {
      transform: scale(0.8);
      opacity: 0;
    }
    50% {
      transform: scale(1.1);
    }
    100% {
      transform: scale(1);
      opacity: 1;
    }
  }

  .bloom-circle {
    position: absolute;
    width: 200px;
    height: 200px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(65, 181, 160, 0.2), transparent);
    animation: bloom-expand 1.5s var(--ease-out);
  }

  @keyframes bloom-expand {
    0% {
      transform: scale(0);
      opacity: 0.8;
    }
    100% {
      transform: scale(3);
      opacity: 0;
    }
  }

  .bloom-icon {
    font-size: 48px;
    color: var(--glow-teal);
    text-shadow: var(--shadow-glow-lg) var(--glow-teal);
    margin-bottom: var(--space-4);
    display: block;
  }

  .modal-header {
    display: flex;
    align-items: center;
    gap: var(--space-3);
    padding: var(--space-4) var(--space-6);
    border-bottom: 1px solid var(--border-subtle);
  }

  .modal-header h2 {
    flex: 1;
    font-size: var(--text-lg);
  }

  .source-count {
    font-size: var(--text-xs);
    color: var(--glow-cyan);
  }

  .close-button {
    width: 28px;
    height: 28px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: none;
    border: none;
    color: var(--text-muted);
    cursor: pointer;
  }

  .modal-content {
    flex: 1;
    overflow-y: auto;
    padding: var(--space-6);
  }

  .step h3 {
    font-size: var(--text-base);
    margin-bottom: var(--space-4);
    color: var(--text-secondary);
  }

  .type-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: var(--space-3);
  }

  .type-option {
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: var(--space-4);
    background: var(--surface-1);
    border: 2px solid var(--border-subtle);
    border-radius: var(--radius-md);
    cursor: pointer;
    transition: all var(--duration-normal) var(--ease-water);
    text-align: center;
  }

  .type-option:hover {
    border-color: var(--type-color);
    background: var(--surface-2);
  }

  .type-option.selected {
    border-color: var(--type-color);
    box-shadow: var(--shadow-glow-sm) var(--type-color);
  }

  .type-icon {
    font-size: var(--text-2xl);
    color: var(--type-color);
    margin-bottom: var(--space-2);
  }

  .type-label {
    font-weight: 500;
    color: var(--text-primary);
    margin-bottom: var(--space-1);
  }

  .type-description {
    font-size: var(--text-xs);
    color: var(--text-muted);
  }

  .field {
    margin-bottom: var(--space-4);
  }

  .field label {
    display: block;
    font-size: var(--text-xs);
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
    margin-bottom: var(--space-1);
  }

  .field input,
  .field textarea {
    width: 100%;
    padding: var(--space-3);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-primary);
    font-family: inherit;
    font-size: var(--text-sm);
  }

  .field input:focus,
  .field textarea:focus {
    outline: none;
    border-color: var(--glow-cyan);
  }

  .concentration-selector {
    display: flex;
    gap: var(--space-3);
    margin-bottom: var(--space-6);
  }

  .concentration-option {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: var(--space-4);
    background: var(--surface-1);
    border: 2px solid var(--border-subtle);
    border-radius: var(--radius-md);
    cursor: pointer;
    transition: all var(--duration-normal) var(--ease-water);
  }

  .concentration-option:hover {
    border-color: var(--glow-teal);
  }

  .concentration-option.selected {
    border-color: var(--glow-teal);
    box-shadow: var(--shadow-glow-sm) var(--glow-teal);
  }

  .concentration-level {
    font-size: var(--text-xl);
    font-weight: 500;
    color: var(--text-primary);
    margin-bottom: var(--space-2);
  }

  .concentration-bar {
    width: 100%;
    height: 4px;
    background: var(--surface-3);
    border-radius: 2px;
    position: relative;
    overflow: hidden;
  }

  .concentration-option.selected .concentration-bar::after {
    content: '';
    position: absolute;
    inset: 0;
    background: linear-gradient(90deg, var(--glow-teal), var(--glow-cyan));
    width: calc(var(--intensity) * 100%);
  }

  .summary h4 {
    font-size: var(--text-xs);
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
    color: var(--text-muted);
    margin-bottom: var(--space-2);
  }

  .summary-row {
    display: flex;
    justify-content: space-between;
    padding: var(--space-2) 0;
    border-bottom: 1px solid var(--border-subtle);
  }

  .summary-row:last-child {
    border-bottom: none;
  }

  .summary-label {
    font-size: var(--text-sm);
    color: var(--text-muted);
  }

  .summary-value {
    font-size: var(--text-sm);
    color: var(--text-primary);
    text-transform: capitalize;
  }

  .modal-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: var(--space-4) var(--space-6);
    border-top: 1px solid var(--border-subtle);
  }

  .step-indicators {
    display: flex;
    gap: var(--space-2);
  }

  .step-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--surface-3);
    transition: background var(--duration-fast) var(--ease-water);
  }

  .step-dot.active {
    background: var(--glow-cyan);
  }

  .footer-actions {
    display: flex;
    gap: var(--space-2);
  }

  .back-button,
  .next-button,
  .harvest-button {
    padding: var(--space-2) var(--space-5);
    border-radius: var(--radius-md);
    font-size: var(--text-sm);
    font-weight: 500;
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .back-button {
    background: none;
    border: 1px solid var(--border-subtle);
    color: var(--text-secondary);
  }

  .next-button {
    background: var(--surface-2);
    border: 1px solid var(--border-visible);
    color: var(--text-primary);
  }

  .harvest-button {
    background: var(--glow-teal);
    border: none;
    color: var(--void-0);
  }

  .harvest-button:hover:not(:disabled) {
    background: var(--glow-cyan);
    box-shadow: var(--shadow-glow-sm) var(--glow-cyan);
  }

  .harvest-button:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }
</style>
