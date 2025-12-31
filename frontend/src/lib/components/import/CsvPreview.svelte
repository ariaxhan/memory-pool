<script lang="ts">
  import type { ParsedRow, ValidationError } from '$lib/utils/csv';
  import { truncate } from '$lib/utils/format';

  let {
    rows,
    errors = []
  }: {
    rows: ParsedRow[];
    errors?: ValidationError[];
  } = $props();

  const columns = $derived(rows.length > 0 ? Object.keys(rows[0]) : []);
  const errorsByRow = $derived(
    errors.reduce((acc, err) => {
      if (!acc[err.row]) acc[err.row] = [];
      acc[err.row].push(err);
      return acc;
    }, {} as Record<number, ValidationError[]>)
  );
</script>

<div class="csv-preview">
  <div class="table-wrapper">
    <table>
      <thead>
        <tr>
          <th class="row-num">#</th>
          {#each columns as col}
            <th>{col}</th>
          {/each}
        </tr>
      </thead>
      <tbody>
        {#each rows as row, index}
          {@const rowNum = index + 2}
          {@const rowErrors = errorsByRow[rowNum] || []}
          <tr class:has-error={rowErrors.length > 0}>
            <td class="row-num mono">{rowNum}</td>
            {#each columns as col}
              {@const cellError = rowErrors.find(e => e.field === col)}
              <td class:error-cell={!!cellError} title={cellError?.message || ''}>
                {#if typeof row[col] === 'string'}
                  {truncate(row[col] as string, 50)}
                {:else}
                  {row[col]}
                {/if}
              </td>
            {/each}
          </tr>
        {/each}
      </tbody>
    </table>
  </div>
</div>

<style>
  .csv-preview {
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    overflow: hidden;
  }

  .table-wrapper {
    max-height: 400px;
    overflow: auto;
  }

  table {
    width: 100%;
    border-collapse: collapse;
    font-size: var(--text-sm);
  }

  th, td {
    padding: var(--space-2) var(--space-3);
    text-align: left;
    border-bottom: 1px solid var(--border-subtle);
    white-space: nowrap;
    max-width: 200px;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  th {
    position: sticky;
    top: 0;
    background: var(--void-2);
    font-size: var(--text-xs);
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
    color: var(--text-muted);
    z-index: 1;
  }

  td {
    color: var(--text-secondary);
  }

  .row-num {
    width: 40px;
    color: var(--text-ghost);
    text-align: center;
  }

  tr:hover td {
    background: var(--surface-2);
  }

  tr.has-error td {
    background: rgba(232, 90, 90, 0.1);
  }

  .error-cell {
    color: var(--glow-coral);
    border-bottom-color: var(--glow-coral);
  }
</style>
