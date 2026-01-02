<script lang="ts">
  import OracleResponse from './OracleResponse.svelte';
  import {
    oracleStats,
    oracleResponse,
    oracleLoading,
    oracleError,
    runEntityAnalysis,
    ORACLE_MODES
  } from '$lib/stores/oracle';

  const modeConfig = ORACLE_MODES.find((m) => m.id === 'entity')!;

  let selectedPerson = $state('');

  let sortedPeople = $derived(
    $oracleStats?.people?.sort((a, b) => b.memory_count - a.memory_count) || []
  );

  async function handleAnalyze() {
    if (selectedPerson) {
      await runEntityAnalysis(selectedPerson);
    }
  }
</script>

<div class="entity-mapper">
  <div class="controls-panel">
    <h3 class="section-title">Relationship Mapping</h3>
    <p class="section-desc">Select a person to trace their trajectory through your memories</p>

    <div class="controls-row">
      <select
        class="person-select"
        bind:value={selectedPerson}
      >
        <option value="">Select a person...</option>
        {#each sortedPeople as person}
          <option value={person.name}>
            {person.name} ({person.memory_count} entries)
          </option>
        {/each}
      </select>

      <button
        class="analyze-btn"
        onclick={handleAnalyze}
        disabled={!selectedPerson || $oracleLoading}
      >
        {$oracleLoading ? 'Mapping...' : 'Map Trajectory'}
      </button>
    </div>
  </div>

  <!-- People grid -->
  <div class="people-grid">
    {#each sortedPeople.slice(0, 12) as person}
      <button
        class="person-card"
        class:selected={selectedPerson === person.name}
        onclick={() => (selectedPerson = person.name)}
      >
        <span class="person-name">{person.name}</span>
        <span class="person-count mono">{person.memory_count}</span>
        {#if person.date_range}
          <span class="person-range mono">
            {person.date_range[0].slice(0, 4)} - {person.date_range[1].slice(0, 4)}
          </span>
        {/if}
        {#if person.avg_toxicity !== undefined}
          <span
            class="person-tox mono"
            style="color: var(--toxicity-{Math.round(person.avg_toxicity)})"
          >
            T:{person.avg_toxicity.toFixed(1)}
          </span>
        {/if}
      </button>
    {/each}
  </div>

  <div class="response-section">
    <OracleResponse
      response={$oracleResponse}
      loading={$oracleLoading}
      error={$oracleError}
      {modeConfig}
    />
  </div>
</div>

<style>
  .entity-mapper {
    display: flex;
    flex-direction: column;
    gap: var(--space-6);
  }

  .controls-panel {
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    padding: var(--space-4);
  }

  .section-title {
    font-size: var(--text-base);
    font-weight: 500;
    color: var(--text-primary);
    margin: 0 0 var(--space-2);
  }

  .section-desc {
    font-size: var(--text-sm);
    color: var(--text-muted);
    margin: 0 0 var(--space-4);
  }

  .controls-row {
    display: flex;
    gap: var(--space-3);
    flex-wrap: wrap;
  }

  .person-select {
    flex: 1;
    min-width: 200px;
    padding: var(--space-2) var(--space-3);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-primary);
    font-size: var(--text-sm);
    cursor: pointer;
  }

  .person-select:focus {
    outline: none;
    border-color: var(--glow-cyan);
  }

  .analyze-btn {
    padding: var(--space-2) var(--space-4);
    background: var(--surface-2);
    border: 1px solid var(--glow-cyan);
    border-radius: var(--radius-md);
    color: var(--glow-cyan);
    font-size: var(--text-sm);
    font-weight: 500;
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .analyze-btn:hover:not(:disabled) {
    background: rgba(92, 207, 230, 0.1);
  }

  .analyze-btn:disabled {
    opacity: 0.4;
    cursor: not-allowed;
  }

  .people-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
    gap: var(--space-3);
  }

  .person-card {
    display: flex;
    flex-direction: column;
    gap: var(--space-1);
    padding: var(--space-3);
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    cursor: pointer;
    text-align: left;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .person-card:hover {
    border-color: var(--glow-cyan);
    background: rgba(92, 207, 230, 0.05);
  }

  .person-card.selected {
    border-color: var(--glow-cyan);
    background: rgba(92, 207, 230, 0.1);
  }

  .person-name {
    font-size: var(--text-sm);
    font-weight: 500;
    color: var(--text-primary);
  }

  .person-count {
    font-size: var(--text-xs);
    color: var(--glow-cyan);
  }

  .person-range {
    font-size: var(--text-xs);
    color: var(--text-muted);
  }

  .person-tox {
    font-size: var(--text-xs);
  }

  .response-section {
    margin-top: var(--space-2);
  }

  .mono {
    font-family: var(--font-mono);
  }
</style>
