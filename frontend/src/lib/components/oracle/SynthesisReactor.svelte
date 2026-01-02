<script lang="ts">
  import OracleResponse from './OracleResponse.svelte';
  import { api } from '$lib/api/client';
  import {
    oracleResponse,
    oracleLoading,
    oracleError,
    runSynthesisAnalysis,
    ORACLE_MODES
  } from '$lib/stores/oracle';
  import { onMount } from 'svelte';

  const modeConfig = ORACLE_MODES.find((m) => m.id === 'synthesis')!;

  let syntheses: any[] = $state([]);
  let synthesis1 = $state('');
  let synthesis2 = $state('');

  onMount(async () => {
    try {
      const data = await api.getSynthesis();
      syntheses = data || [];
    } catch {
      syntheses = [];
    }
  });

  let groupedSyntheses = $derived(() => {
    const groups: Record<string, any[]> = {};
    for (const s of syntheses) {
      const type = s.type || 'unknown';
      if (!groups[type]) groups[type] = [];
      groups[type].push(s);
    }
    return groups;
  });

  async function handleAnalyze() {
    if (synthesis1 && synthesis2) {
      await runSynthesisAnalysis(synthesis1, synthesis2);
    }
  }

  function randomCollision() {
    if (syntheses.length >= 2) {
      const shuffled = [...syntheses].sort(() => Math.random() - 0.5);
      synthesis1 = shuffled[0].id;
      synthesis2 = shuffled[1].id;
    }
  }
</script>

<div class="synthesis-reactor">
  <div class="controls-panel">
    <h3 class="section-title">Synthesis Collision</h3>
    <p class="section-desc">Combine two syntheses to create new insights</p>

    <div class="controls-row">
      <select class="synthesis-select" bind:value={synthesis1}>
        <option value="">Select synthesis 1...</option>
        {#each Object.entries(groupedSyntheses()) as [type, items]}
          <optgroup label={type.toUpperCase()}>
            {#each items as s}
              <option value={s.id}>[{s.type}] {s.label}</option>
            {/each}
          </optgroup>
        {/each}
      </select>

      <span class="collision-symbol">+</span>

      <select class="synthesis-select" bind:value={synthesis2}>
        <option value="">Select synthesis 2...</option>
        {#each Object.entries(groupedSyntheses()) as [type, items]}
          <optgroup label={type.toUpperCase()}>
            {#each items as s}
              <option value={s.id}>[{s.type}] {s.label}</option>
            {/each}
          </optgroup>
        {/each}
      </select>
    </div>

    <div class="actions-row">
      <button class="random-btn" onclick={randomCollision}>
        Random Collision
      </button>
      <button
        class="analyze-btn"
        onclick={handleAnalyze}
        disabled={!synthesis1 || !synthesis2 || $oracleLoading}
      >
        {$oracleLoading ? 'Reacting...' : 'React'}
      </button>
    </div>
  </div>

  <!-- Type breakdown -->
  <div class="types-grid">
    {#each Object.entries(groupedSyntheses()) as [type, items]}
      <div class="type-card" class:medicine={type === 'medicine'} class:toxin={type === 'toxin'} class:fuel={type === 'fuel'} class:material={type === 'material'}>
        <span class="type-name">{type}</span>
        <span class="type-count mono">{items.length}</span>
      </div>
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
  .synthesis-reactor {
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
    align-items: center;
    margin-bottom: var(--space-4);
  }

  .synthesis-select {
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

  .synthesis-select:focus {
    outline: none;
    border-color: var(--glow-amber);
  }

  .collision-symbol {
    font-size: var(--text-xl);
    color: var(--glow-amber);
    font-weight: 600;
  }

  .actions-row {
    display: flex;
    gap: var(--space-3);
  }

  .random-btn {
    padding: var(--space-2) var(--space-4);
    background: var(--void-3);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-secondary);
    font-size: var(--text-sm);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .random-btn:hover {
    border-color: var(--glow-amber);
    color: var(--glow-amber);
  }

  .analyze-btn {
    padding: var(--space-2) var(--space-4);
    background: var(--surface-2);
    border: 1px solid var(--glow-amber);
    border-radius: var(--radius-md);
    color: var(--glow-amber);
    font-size: var(--text-sm);
    font-weight: 500;
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .analyze-btn:hover:not(:disabled) {
    background: rgba(230, 169, 89, 0.1);
  }

  .analyze-btn:disabled {
    opacity: 0.4;
    cursor: not-allowed;
  }

  .types-grid {
    display: flex;
    gap: var(--space-3);
    flex-wrap: wrap;
  }

  .type-card {
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: var(--space-3) var(--space-4);
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    min-width: 80px;
  }

  .type-card.medicine { border-color: var(--glow-teal); }
  .type-card.toxin { border-color: var(--glow-coral); }
  .type-card.fuel { border-color: var(--glow-amber); }
  .type-card.material { border-color: var(--glow-cyan); }

  .type-name {
    font-size: var(--text-xs);
    color: var(--text-secondary);
    text-transform: uppercase;
    margin-bottom: var(--space-1);
  }

  .type-count {
    font-size: var(--text-lg);
    color: var(--text-primary);
    font-weight: 500;
  }

  .response-section {
    margin-top: var(--space-2);
  }

  .mono {
    font-family: var(--font-mono);
  }
</style>
