<script lang="ts">
  import type { ValidationError } from '$lib/utils/csv';

  let { errors }: { errors: ValidationError[] } = $props();

  // Separate warnings from errors
  const actualErrors = $derived(errors.filter(e => e.severity !== 'warning'));
  const warnings = $derived(errors.filter(e => e.severity === 'warning'));

  // Group errors by row
  const groupedErrors = $derived(
    actualErrors.reduce((acc, err) => {
      if (!acc[err.row]) acc[err.row] = [];
      acc[err.row].push(err);
      return acc;
    }, {} as Record<number, ValidationError[]>)
  );

  // Group warnings by row
  const groupedWarnings = $derived(
    warnings.reduce((acc, err) => {
      if (!acc[err.row]) acc[err.row] = [];
      acc[err.row].push(err);
      return acc;
    }, {} as Record<number, ValidationError[]>)
  );
</script>

{#if actualErrors.length > 0}
  <div class="validation-errors">
    <div class="error-header">
      <span class="error-icon">⚠</span>
      <span class="error-count">{actualErrors.length} validation error{actualErrors.length !== 1 ? 's' : ''}</span>
    </div>

    <div class="error-list">
      {#each Object.entries(groupedErrors) as [row, rowErrors]}
        <div class="error-row">
          <span class="row-label mono">Row {row}</span>
          <ul class="row-errors">
            {#each rowErrors as error}
              <li>
                <span class="field-name mono">{error.field}:</span>
                <span class="error-message">{error.message}</span>
              </li>
            {/each}
          </ul>
        </div>
      {/each}
    </div>
  </div>
{/if}

{#if warnings.length > 0}
  <div class="validation-warnings">
    <div class="warning-header">
      <span class="warning-icon">⚠</span>
      <span class="warning-count">{warnings.length} warning{warnings.length !== 1 ? 's' : ''}</span>
      <span class="warning-note">(will not block import)</span>
    </div>

    <div class="warning-list">
      {#each Object.entries(groupedWarnings) as [row, rowWarnings]}
        <div class="warning-row">
          <span class="row-label mono">Row {row}</span>
          <ul class="row-warnings">
            {#each rowWarnings as warning}
              <li>
                <span class="field-name mono">{warning.field}:</span>
                <span class="warning-message">{warning.message}</span>
              </li>
            {/each}
          </ul>
        </div>
      {/each}
    </div>
  </div>
{/if}

<style>
  .validation-errors {
    background: rgba(232, 90, 90, 0.1);
    border: 1px solid rgba(232, 90, 90, 0.3);
    border-radius: var(--radius-md);
    overflow: hidden;
    margin-bottom: var(--space-3);
  }

  .validation-warnings {
    background: rgba(255, 184, 77, 0.1);
    border: 1px solid rgba(255, 184, 77, 0.3);
    border-radius: var(--radius-md);
    overflow: hidden;
  }

  .error-header,
  .warning-header {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    padding: var(--space-3) var(--space-4);
  }

  .error-header {
    background: rgba(232, 90, 90, 0.1);
    border-bottom: 1px solid rgba(232, 90, 90, 0.2);
  }

  .warning-header {
    background: rgba(255, 184, 77, 0.1);
    border-bottom: 1px solid rgba(255, 184, 77, 0.2);
  }

  .error-icon {
    color: var(--glow-coral);
  }

  .warning-icon {
    color: var(--glow-amber);
  }

  .error-count {
    font-size: var(--text-sm);
    font-weight: 500;
    color: var(--glow-coral);
  }

  .warning-count {
    font-size: var(--text-sm);
    font-weight: 500;
    color: var(--glow-amber);
  }

  .warning-note {
    font-size: var(--text-xs);
    color: var(--text-muted);
    margin-left: auto;
  }

  .error-list,
  .warning-list {
    padding: var(--space-3) var(--space-4);
    max-height: 200px;
    overflow-y: auto;
  }

  .error-row,
  .warning-row {
    margin-bottom: var(--space-3);
  }

  .error-row:last-child,
  .warning-row:last-child {
    margin-bottom: 0;
  }

  .error-row .row-label {
    font-size: var(--text-xs);
    color: var(--glow-coral);
    display: block;
    margin-bottom: var(--space-1);
  }

  .warning-row .row-label {
    font-size: var(--text-xs);
    color: var(--glow-amber);
    display: block;
    margin-bottom: var(--space-1);
  }

  .row-errors,
  .row-warnings {
    list-style: none;
    font-size: var(--text-xs);
  }

  .row-errors li,
  .row-warnings li {
    padding: var(--space-1) 0;
    padding-left: var(--space-4);
    color: var(--text-secondary);
  }

  .field-name {
    color: var(--text-muted);
  }

  .error-message,
  .warning-message {
    color: var(--text-primary);
  }
</style>
