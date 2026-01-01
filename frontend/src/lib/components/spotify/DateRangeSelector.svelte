<script lang="ts">
  let {
    startDate = $bindable(''),
    endDate = $bindable(''),
    optional = false
  }: {
    startDate: string;
    endDate: string;
    optional?: boolean;
  } = $props();

  // Set default dates
  function setLastWeek() {
    const end = new Date();
    const start = new Date();
    start.setDate(start.getDate() - 7);
    startDate = start.toISOString().split('T')[0];
    endDate = end.toISOString().split('T')[0];
  }

  function setLastMonth() {
    const end = new Date();
    const start = new Date();
    start.setMonth(start.getMonth() - 1);
    startDate = start.toISOString().split('T')[0];
    endDate = end.toISOString().split('T')[0];
  }

  function setLastYear() {
    const end = new Date();
    const start = new Date();
    start.setFullYear(start.getFullYear() - 1);
    startDate = start.toISOString().split('T')[0];
    endDate = end.toISOString().split('T')[0];
  }

  function clearDates() {
    startDate = '';
    endDate = '';
  }
</script>

<div class="date-range">
  <div class="quick-select">
    <span class="label">Quick select:</span>
    <button type="button" onclick={setLastWeek}>Last 7 days</button>
    <button type="button" onclick={setLastMonth}>Last month</button>
    <button type="button" onclick={setLastYear}>Last year</button>
    {#if optional}
      <button type="button" onclick={clearDates}>All time</button>
    {/if}
  </div>

  <div class="inputs">
    <div class="field">
      <label for="start-date">From{optional ? ' (optional)' : ''}</label>
      <input
        id="start-date"
        type="date"
        bind:value={startDate}
      />
    </div>

    <span class="separator">to</span>

    <div class="field">
      <label for="end-date">To{optional ? ' (optional)' : ''}</label>
      <input
        id="end-date"
        type="date"
        bind:value={endDate}
      />
    </div>
  </div>
</div>

<style>
  .date-range {
    display: flex;
    flex-direction: column;
    gap: var(--space-4);
  }

  .quick-select {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    flex-wrap: wrap;
  }

  .quick-select .label {
    font-size: var(--text-sm);
    color: var(--text-muted);
  }

  .quick-select button {
    padding: var(--space-1) var(--space-3);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    color: var(--text-secondary);
    font-size: var(--text-xs);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .quick-select button:hover {
    background: var(--surface-2);
    color: var(--text-primary);
    border-color: var(--border-visible);
  }

  .inputs {
    display: flex;
    align-items: flex-end;
    gap: var(--space-3);
  }

  .field {
    display: flex;
    flex-direction: column;
    gap: var(--space-1);
  }

  label {
    font-size: var(--text-xs);
    color: var(--text-muted);
  }

  input[type="date"] {
    padding: var(--space-2) var(--space-3);
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-primary);
    font-size: var(--text-sm);
    cursor: pointer;
    transition: border-color var(--duration-fast) var(--ease-water);
  }

  input[type="date"]:focus {
    outline: none;
    border-color: var(--glow-teal);
  }

  /* Style the date input icons for dark mode */
  input[type="date"]::-webkit-calendar-picker-indicator {
    filter: invert(0.8);
    cursor: pointer;
  }

  .separator {
    padding-bottom: var(--space-2);
    color: var(--text-muted);
    font-size: var(--text-sm);
  }
</style>
