<script lang="ts">
  import type { MemoryMatter } from '$lib/stores/matter';
  import MatterCard from './MatterCard.svelte';

  let {
    items,
    isLoading = false,
    selectedId = null,
    onSelect
  }: {
    items: MemoryMatter[];
    isLoading?: boolean;
    selectedId?: string | null;
    onSelect: (id: string | null) => void;
  } = $props();
</script>

<div class="matter-list">
  {#if isLoading}
    <div class="loading-state">
      <div class="sonar-ping"></div>
      <p class="muted">Scanning the depths...</p>
    </div>
  {:else if items.length === 0}
    <div class="empty-state">
      <span class="empty-icon">◈</span>
      <h3>The pool is empty</h3>
      <p class="muted">Import memory matter to begin</p>
    </div>
  {:else}
    <div class="list-content">
      {#each items as item (item.id)}
        <MatterCard
          {item}
          isSelected={selectedId === item.id}
          onClick={() => onSelect(selectedId === item.id ? null : item.id)}
        />
      {/each}
    </div>
  {/if}
</div>

<style>
  .matter-list {
    height: 100%;
    overflow-y: auto;
  }

  .loading-state,
  .empty-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: var(--space-16);
    text-align: center;
    min-height: 300px;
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

  .list-content {
    display: flex;
    flex-direction: column;
    gap: var(--space-2);
    padding: var(--space-1);
  }
</style>
