<script lang="ts">
  import { onMount } from 'svelte';
  import OutputCard from '$lib/components/synthesis/OutputCard.svelte';
  import HarvestModal from '$lib/components/synthesis/HarvestModal.svelte';
  import { synthesis, fetchSynthesis } from '$lib/stores/synthesis';
  import { selectedMatterIds } from '$lib/stores/matter';

  let isLoading = $state(true);
  let showHarvestModal = $state(false);
  let typeFilter = $state<string | null>(null);

  const synthesisTypes = ['medicine', 'material', 'fuel', 'toxin', 'unknown'];

  onMount(async () => {
    await fetchSynthesis();
    isLoading = false;
  });

  $effect(() => {
    fetchSynthesis(typeFilter);
  });

  function getTypeIcon(type: string): string {
    const icons: Record<string, string> = {
      medicine: '✦',
      material: '◆',
      fuel: '◈',
      toxin: '◇',
      unknown: '○'
    };
    return icons[type] || '○';
  }
</script>

<div class="synthesize-page animate-fade-in">
  <header class="page-header">
    <div class="header-content">
      <h1>Synthesis Outputs</h1>
      <p class="muted">Harvested insights and patterns</p>
    </div>

    {#if $selectedMatterIds.length > 0}
      <button class="harvest-button" onclick={() => showHarvestModal = true}>
        <span class="button-icon">◇</span>
        Harvest from {$selectedMatterIds.length} selected
      </button>
    {/if}
  </header>

  <!-- Type filters -->
  <div class="type-filters">
    <button
      class="type-filter"
      class:active={typeFilter === null}
      onclick={() => typeFilter = null}
    >
      All
    </button>
    {#each synthesisTypes as type}
      <button
        class="type-filter"
        class:active={typeFilter === type}
        onclick={() => typeFilter = type}
      >
        <span class="filter-icon">{getTypeIcon(type)}</span>
        {type}
      </button>
    {/each}
  </div>

  <!-- Synthesis list -->
  <div class="synthesis-grid">
    {#if isLoading}
      <div class="loading-state">
        <div class="sonar-ping"></div>
        <p class="muted">Retrieving synthesis outputs...</p>
      </div>
    {:else if $synthesis.length === 0}
      <div class="empty-state">
        <span class="empty-icon">◇</span>
        <h3>Nothing harvested yet</h3>
        <p class="muted">Select memory matter and synthesize to create outputs</p>
      </div>
    {:else}
      {#each $synthesis as output (output.id)}
        <OutputCard {output} />
      {/each}
    {/if}
  </div>
</div>

{#if showHarvestModal}
  <HarvestModal
    selectedIds={$selectedMatterIds}
    onClose={() => showHarvestModal = false}
    onSuccess={() => {
      showHarvestModal = false;
      fetchSynthesis();
    }}
  />
{/if}

<style>
  .synthesize-page {
    max-width: 1200px;
    margin: 0 auto;
  }

  .page-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: var(--space-6);
  }

  .header-content h1 {
    margin-bottom: var(--space-2);
  }

  .harvest-button {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    padding: var(--space-3) var(--space-5);
    background: var(--glow-teal);
    border: none;
    border-radius: var(--radius-md);
    color: var(--void-0);
    font-weight: 500;
    cursor: pointer;
    transition: all var(--duration-normal) var(--ease-water);
  }

  .harvest-button:hover {
    background: var(--glow-cyan);
    box-shadow: var(--shadow-glow-md) var(--glow-cyan);
  }

  .button-icon {
    font-size: var(--text-lg);
  }

  .type-filters {
    display: flex;
    gap: var(--space-2);
    margin-bottom: var(--space-6);
    flex-wrap: wrap;
  }

  .type-filter {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    padding: var(--space-2) var(--space-4);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-secondary);
    font-size: var(--text-sm);
    cursor: pointer;
    transition: all var(--duration-normal) var(--ease-water);
    text-transform: capitalize;
  }

  .type-filter:hover {
    background: var(--surface-2);
    color: var(--text-primary);
  }

  .type-filter.active {
    background: var(--surface-3);
    border-color: var(--glow-cyan);
    color: var(--glow-cyan);
  }

  .filter-icon {
    font-size: var(--text-base);
  }

  .synthesis-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
    gap: var(--space-4);
  }

  .loading-state,
  .empty-state {
    grid-column: 1 / -1;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: var(--space-16);
    text-align: center;
  }

  .sonar-ping {
    width: 60px;
    height: 60px;
    border-radius: 50%;
    border: 2px solid var(--glow-cyan);
    animation: sonar-ping 2s var(--ease-out) infinite;
    margin-bottom: var(--space-4);
  }

  .empty-icon {
    font-size: 48px;
    color: var(--text-ghost);
    margin-bottom: var(--space-4);
  }

  .empty-state h3 {
    margin-bottom: var(--space-2);
    color: var(--text-secondary);
  }
</style>
