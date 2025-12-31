<script lang="ts">
  import type { ValidationError } from '$lib/utils/csv';

  let { errors }: { errors: ValidationError[] } = $props();

  // Group errors by row
  const groupedErrors = $derived(
    errors.reduce((acc, err) => {
      if (!acc[err.row]) acc[err.row] = [];
      acc[err.row].push(err);
      return acc;
    }, {} as Record<number, ValidationError[]>)
  );
</script>

<div class="validation-errors">
  <div class="error-header">
    <span class="error-icon">⚠</span>
    <span class="error-count">{errors.length} validation error{errors.length !== 1 ? 's' : ''}</span>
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

<style>
  .validation-errors {
    background: rgba(232, 90, 90, 0.1);
    border: 1px solid rgba(232, 90, 90, 0.3);
    border-radius: var(--radius-md);
    overflow: hidden;
  }

  .error-header {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    padding: var(--space-3) var(--space-4);
    background: rgba(232, 90, 90, 0.1);
    border-bottom: 1px solid rgba(232, 90, 90, 0.2);
  }

  .error-icon {
    color: var(--glow-coral);
  }

  .error-count {
    font-size: var(--text-sm);
    font-weight: 500;
    color: var(--glow-coral);
  }

  .error-list {
    padding: var(--space-3) var(--space-4);
    max-height: 200px;
    overflow-y: auto;
  }

  .error-row {
    margin-bottom: var(--space-3);
  }

  .error-row:last-child {
    margin-bottom: 0;
  }

  .row-label {
    font-size: var(--text-xs);
    color: var(--glow-coral);
    display: block;
    margin-bottom: var(--space-1);
  }

  .row-errors {
    list-style: none;
    font-size: var(--text-xs);
  }

  .row-errors li {
    padding: var(--space-1) 0;
    padding-left: var(--space-4);
    color: var(--text-secondary);
  }

  .field-name {
    color: var(--text-muted);
  }

  .error-message {
    color: var(--text-primary);
  }
</style>
