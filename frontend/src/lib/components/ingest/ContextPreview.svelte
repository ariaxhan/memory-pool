<script lang="ts">
  interface ContextMemory {
    id: string;
    date: string;
    layers: string;
    preview: string;
    toxicity: number;
    nutrient: number;
    tags: string;
  }

  let {
    memories = [],
    isCollapsed = false,
    onToggle
  }: {
    memories: ContextMemory[];
    isCollapsed?: boolean;
    onToggle?: () => void;
  } = $props();
</script>

<div class="context-preview">
  <button class="context-header" onclick={onToggle}>
    <span class="header-icon">{isCollapsed ? '+' : '-'}</span>
    <span class="header-title">Retrieved Context</span>
    <span class="header-count">{memories.length} memories</span>
  </button>

  {#if !isCollapsed}
    <div class="context-list">
      {#if memories.length === 0}
        <div class="no-context">
          No relevant context found. Parsing without pool awareness.
        </div>
      {:else}
        {#each memories as mem (mem.id)}
          <div class="context-item">
            <div class="context-meta">
              <span class="context-id">{mem.id}</span>
              <span class="context-date">{mem.date}</span>
              <span class="context-layers">{mem.layers}</span>
            </div>
            <div class="context-content">{mem.preview}</div>
            <div class="context-scores">
              <span class="score toxicity" title="Toxicity">T:{mem.toxicity}</span>
              <span class="score nutrient" title="Nutrient">N:{mem.nutrient}</span>
            </div>
          </div>
        {/each}
      {/if}
    </div>
  {/if}
</div>

<style>
  .context-preview {
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    overflow: hidden;
  }

  .context-header {
    width: 100%;
    display: flex;
    align-items: center;
    gap: var(--space-3);
    padding: var(--space-3) var(--space-4);
    background: var(--surface-0);
    border: none;
    color: var(--text-secondary);
    font-size: var(--text-sm);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .context-header:hover {
    background: var(--surface-1);
    color: var(--text-primary);
  }

  .header-icon {
    font-family: monospace;
    color: var(--text-muted);
  }

  .header-title {
    flex: 1;
    text-align: left;
  }

  .header-count {
    color: var(--text-muted);
    font-size: var(--text-xs);
  }

  .context-list {
    padding: var(--space-2);
    display: flex;
    flex-direction: column;
    gap: var(--space-2);
    max-height: 300px;
    overflow-y: auto;
  }

  .no-context {
    padding: var(--space-4);
    color: var(--text-muted);
    font-size: var(--text-sm);
    font-style: italic;
    text-align: center;
  }

  .context-item {
    padding: var(--space-3);
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
  }

  .context-meta {
    display: flex;
    gap: var(--space-3);
    margin-bottom: var(--space-2);
    font-size: var(--text-xs);
  }

  .context-id {
    color: var(--glow-cyan);
    font-family: monospace;
  }

  .context-date {
    color: var(--text-muted);
  }

  .context-layers {
    color: var(--text-secondary);
  }

  .context-content {
    font-size: var(--text-sm);
    color: var(--text-primary);
    line-height: 1.5;
    margin-bottom: var(--space-2);
  }

  .context-scores {
    display: flex;
    gap: var(--space-2);
  }

  .score {
    font-size: var(--text-xs);
    font-family: monospace;
    padding: var(--space-1) var(--space-2);
    border-radius: var(--radius-sm);
    background: var(--void-3);
  }

  .score.toxicity {
    color: var(--glow-coral);
  }

  .score.nutrient {
    color: var(--glow-teal);
  }
</style>
