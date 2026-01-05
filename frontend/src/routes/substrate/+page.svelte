<script lang="ts">
  import TextIngest from '$lib/components/substrate/TextIngest.svelte';
  import CsvImport from '$lib/components/substrate/CsvImport.svelte';
  import VisionProcess from '$lib/components/substrate/VisionProcess.svelte';

  type InputMode = 'text' | 'csv' | 'vision' | 'culture';

  let mode = $state<InputMode>('text');

  const modes = [
    { id: 'text' as const, label: 'Text', icon: '◍', description: 'Parse raw text' },
    { id: 'csv' as const, label: 'CSV', icon: '↓', description: 'Import structured data' },
    { id: 'vision' as const, label: 'Vision', icon: '▣', description: 'Process images' },
    { id: 'culture' as const, label: 'Culture', icon: '♪', description: 'Sonic memory' }
  ];
</script>

<div class="substrate-page animate-fade-in">
  <header class="page-header">
    <div>
      <h1>Substrate</h1>
      <p class="subtitle">Raw input → Memory matter</p>
    </div>
  </header>

  <!-- Mode selector -->
  <div class="mode-selector">
    {#each modes as m}
      <button
        class="mode-tab"
        class:active={mode === m.id}
        onclick={() => mode = m.id}
        type="button"
      >
        <span class="mode-icon">{m.icon}</span>
        <div class="mode-text">
          <span class="mode-label">{m.label}</span>
          <span class="mode-description">{m.description}</span>
        </div>
      </button>
    {/each}
  </div>

  <!-- Content area -->
  <div class="mode-content">
    {#if mode === 'text'}
      <TextIngest />
    {:else if mode === 'csv'}
      <CsvImport />
    {:else if mode === 'vision'}
      <VisionProcess />
    {:else if mode === 'culture'}
      {#await import('$lib/components/substrate/CultureMode.svelte') then { default: CultureMode }}
        <CultureMode />
      {/await}
    {/if}
  </div>
</div>

<style>
  .substrate-page {
    max-width: 1200px;
    margin: 0 auto;
    padding: var(--space-6);
  }

  .page-header {
    margin-bottom: var(--space-6);
  }

  .page-header h1 {
    margin: 0;
    font-size: var(--text-2xl);
    font-weight: 500;
    color: var(--text-primary);
  }

  .subtitle {
    margin: var(--space-1) 0 0 0;
    font-size: var(--text-sm);
    color: var(--text-muted);
  }

  .mode-selector {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: var(--space-3);
    margin-bottom: var(--space-8);
  }

  .mode-tab {
    display: flex;
    align-items: center;
    gap: var(--space-3);
    padding: var(--space-4);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-secondary);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
    text-align: left;
  }

  .mode-tab:hover {
    background: var(--surface-2);
    border-color: var(--border-visible);
  }

  .mode-tab.active {
    background: var(--surface-2);
    border-color: var(--glow-cyan);
    color: var(--text-primary);
  }

  .mode-tab.active .mode-icon {
    color: var(--glow-cyan);
    text-shadow: var(--shadow-glow-sm) var(--glow-cyan);
  }

  .mode-icon {
    font-size: var(--text-xl);
    flex-shrink: 0;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .mode-text {
    display: flex;
    flex-direction: column;
    gap: var(--space-1);
    min-width: 0;
  }

  .mode-label {
    font-size: var(--text-base);
    font-weight: 500;
  }

  .mode-description {
    font-size: var(--text-xs);
    color: var(--text-muted);
  }

  .mode-content {
    min-height: 400px;
  }

  @media (max-width: 768px) {
    .mode-selector {
      grid-template-columns: 1fr;
    }
  }
</style>

