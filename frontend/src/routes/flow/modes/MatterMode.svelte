<script lang="ts">
  import { onMount } from 'svelte';
  import MatterList from '$lib/components/matter/MatterList.svelte';
  import MatterDetail from '$lib/components/matter/MatterDetail.svelte';
  import FilterBar from '$lib/components/matter/FilterBar.svelte';
  import { matter, fetchMatter, selectedMatter, selectMatter } from '$lib/stores/matter';
  import type { MatterFilters } from '$lib/stores/matter';

  let filters: MatterFilters = $state({});
  let isLoading = $state(true);

  onMount(async () => {
    await fetchMatter(filters);
    isLoading = false;
  });

  async function handleFilterChange(newFilters: MatterFilters) {
    filters = newFilters;
    isLoading = true;
    await fetchMatter(filters);
    isLoading = false;
  }
</script>

<div class="matter-page animate-fade-in">
  <header class="page-header">
    <div class="header-content">
      <h1>Memory Matter</h1>
      <p class="muted">Browse and inspect pool contents</p>
    </div>
    <div class="header-stats mono">
      <span class="stat-value">{$matter.length}</span>
      <span class="stat-label">entries</span>
    </div>
  </header>

  <FilterBar {filters} onFilterChange={handleFilterChange} />

  <div class="matter-layout">
    <section class="list-section">
      <MatterList
        items={$matter}
        {isLoading}
        selectedId={$selectedMatter?.id}
        onSelect={selectMatter}
      />
    </section>

    {#if $selectedMatter}
      <aside class="detail-section">
        <MatterDetail
          item={$selectedMatter}
          onClose={() => selectMatter(null)}
        />
      </aside>
    {/if}
  </div>
</div>

<style>
  .matter-page {
    display: flex;
    flex-direction: column;
    height: calc(100vh - var(--space-16));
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

  .header-stats {
    text-align: right;
  }

  .stat-value {
    font-size: var(--text-2xl);
    color: var(--glow-cyan);
  }

  .stat-label {
    display: block;
    font-size: var(--text-xs);
    color: var(--text-muted);
  }

  .matter-layout {
    display: flex;
    flex: 1;
    gap: var(--space-6);
    min-height: 0;
  }

  .list-section {
    flex: 1;
    min-width: 0;
    overflow: hidden;
  }

  .detail-section {
    width: 400px;
    flex-shrink: 0;
  }

  @media (max-width: 1200px) {
    .detail-section {
      position: fixed;
      right: 0;
      top: 0;
      bottom: 0;
      width: 100%;
      max-width: 450px;
      z-index: 40;
      background: var(--void-1);
      border-left: 1px solid var(--border-visible);
    }
  }
</style>
