<script lang="ts">
  import type { ContextUsed } from '$lib/stores/chat';

  interface Props {
    context: ContextUsed | null;
    isOpen: boolean;
    onclose: () => void;
  }

  let { context, isOpen, onclose }: Props = $props();
</script>

{#if isOpen && context}
  <div class="context-panel">
    <div class="panel-header">
      <h3>Context Used</h3>
      <button type="button" class="close-btn" onclick={onclose}>x</button>
    </div>

    <div class="panel-content">
      <!-- Summary -->
      <div class="summary">
        <div class="stat">
          <span class="stat-value">{context.memory_count}</span>
          <span class="stat-label">memories</span>
        </div>
        <div class="stat">
          <span class="stat-value">{context.synthesis_count}</span>
          <span class="stat-label">syntheses</span>
        </div>
        <div class="stat">
          <span class="stat-value health-{context.pool_health}">{context.pool_health}</span>
          <span class="stat-label">pool health</span>
        </div>
      </div>

      <!-- Filters Applied -->
      {#if context.filters_applied}
        <div class="section">
          <h4>Filters Applied</h4>

          {#if context.filters_applied.mentions && Object.keys(context.filters_applied.mentions).length > 0}
            <div class="filter-group">
              <span class="filter-label">@ Mentions:</span>
              <div class="filter-tags">
                {#each Object.entries(context.filters_applied.mentions) as [key, value]}
                  <span class="filter-tag mention">@{key}: {JSON.stringify(value)}</span>
                {/each}
              </div>
            </div>
          {/if}

          {#if context.filters_applied.mention_filters && Object.keys(context.filters_applied.mention_filters).length > 0}
            <div class="filter-group">
              <span class="filter-label">Converted Filters:</span>
              <div class="filter-tags">
                {#each Object.entries(context.filters_applied.mention_filters) as [key, value]}
                  <span class="filter-tag">{key}: {JSON.stringify(value)}</span>
                {/each}
              </div>
            </div>
          {/if}

          {#if context.filters_applied.session_focus && Object.keys(context.filters_applied.session_focus).length > 0}
            <div class="filter-group">
              <span class="filter-label">Session Focus:</span>
              <div class="filter-tags">
                {#each Object.entries(context.filters_applied.session_focus) as [key, value]}
                  <span class="filter-tag focus">{key}: {value}</span>
                {/each}
              </div>
            </div>
          {/if}

          {#if context.filters_applied.analysis && Object.keys(context.filters_applied.analysis).length > 0}
            <div class="filter-group">
              <span class="filter-label">LLM Analysis:</span>
              <div class="analysis-content">
                {#if context.filters_applied.analysis.keywords}
                  <div class="analysis-item">
                    <span class="analysis-label">Keywords:</span>
                    <span class="analysis-value">{(context.filters_applied.analysis.keywords as string[]).join(', ')}</span>
                  </div>
                {/if}
                {#if context.filters_applied.analysis.people}
                  <div class="analysis-item">
                    <span class="analysis-label">People:</span>
                    <span class="analysis-value">{(context.filters_applied.analysis.people as string[]).join(', ')}</span>
                  </div>
                {/if}
                {#if context.filters_applied.analysis.layers}
                  <div class="analysis-item">
                    <span class="analysis-label">Layers:</span>
                    <span class="analysis-value">{(context.filters_applied.analysis.layers as string[]).join(', ')}</span>
                  </div>
                {/if}
              </div>
            </div>
          {/if}
        </div>
      {/if}

      <!-- Memory Details -->
      {#if context.details?.memories && context.details.memories.length > 0}
        <div class="section">
          <h4>Memories Used ({context.details.total_memories} total)</h4>
          <div class="memory-list">
            {#each context.details.memories as mem}
              <div class="memory-item">
                <div class="memory-header">
                  <span class="memory-id">{mem.id}</span>
                  <span class="memory-date">{mem.date}</span>
                  <span class="memory-metrics">
                    <span class="tox" title="Toxicity">T:{mem.toxicity}</span>
                    <span class="nut" title="Nutrient">N:{mem.nutrient}</span>
                  </span>
                </div>
                <div class="memory-preview">{mem.preview}</div>
                <div class="memory-layers">{mem.layers}</div>
              </div>
            {/each}
          </div>
        </div>
      {/if}

      <!-- Synthesis Details -->
      {#if context.details?.syntheses && context.details.syntheses.length > 0}
        <div class="section">
          <h4>Syntheses Used ({context.details.total_syntheses} total)</h4>
          <div class="synthesis-list">
            {#each context.details.syntheses as syn}
              <div class="synthesis-item">
                <span class="syn-id">{syn.id}</span>
                <span class="syn-type type-{syn.type}">{syn.type}</span>
                <span class="syn-label">{syn.label}</span>
              </div>
            {/each}
          </div>
        </div>
      {/if}
    </div>
  </div>
{/if}

<style>
  .context-panel {
    background: var(--void-1);
    border: 1px solid var(--border-visible);
    border-radius: var(--radius-lg);
    overflow: hidden;
    max-height: 500px;
    display: flex;
    flex-direction: column;
  }

  .panel-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: var(--space-3) var(--space-4);
    background: var(--void-2);
    border-bottom: 1px solid var(--border-subtle);
  }

  .panel-header h3 {
    margin: 0;
    font-size: var(--text-sm);
    font-weight: 500;
    color: var(--text-primary);
  }

  .close-btn {
    padding: var(--space-1) var(--space-2);
    background: transparent;
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    color: var(--text-muted);
    cursor: pointer;
    font-size: var(--text-sm);
  }

  .close-btn:hover {
    border-color: var(--glow-coral);
    color: var(--glow-coral);
  }

  .panel-content {
    padding: var(--space-4);
    overflow-y: auto;
    flex: 1;
  }

  .summary {
    display: flex;
    gap: var(--space-4);
    margin-bottom: var(--space-4);
    padding-bottom: var(--space-4);
    border-bottom: 1px solid var(--border-subtle);
  }

  .stat {
    display: flex;
    flex-direction: column;
    align-items: center;
  }

  .stat-value {
    font-size: var(--text-lg);
    font-weight: 600;
    color: var(--glow-cyan);
  }

  .stat-value.health-thriving { color: var(--glow-teal); }
  .stat-value.health-stressed { color: var(--glow-amber); }
  .stat-value.health-traumatized { color: var(--glow-coral); }

  .stat-label {
    font-size: var(--text-xs);
    color: var(--text-muted);
  }

  .section {
    margin-bottom: var(--space-4);
  }

  .section h4 {
    margin: 0 0 var(--space-2) 0;
    font-size: var(--text-xs);
    font-weight: 500;
    color: var(--text-secondary);
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
  }

  .filter-group {
    margin-bottom: var(--space-2);
  }

  .filter-label {
    font-size: var(--text-xs);
    color: var(--text-muted);
    display: block;
    margin-bottom: var(--space-1);
  }

  .filter-tags {
    display: flex;
    flex-wrap: wrap;
    gap: var(--space-1);
  }

  .filter-tag {
    padding: var(--space-1) var(--space-2);
    background: var(--surface-1);
    border-radius: var(--radius-sm);
    font-size: var(--text-xs);
    font-family: var(--font-mono);
    color: var(--text-secondary);
  }

  .filter-tag.mention {
    color: var(--glow-teal);
    border: 1px solid var(--glow-teal);
    background: rgba(76, 217, 196, 0.1);
  }

  .filter-tag.focus {
    color: var(--glow-violet);
    border: 1px solid var(--glow-violet);
    background: rgba(157, 134, 231, 0.1);
  }

  .analysis-content {
    background: var(--surface-0);
    padding: var(--space-2);
    border-radius: var(--radius-sm);
  }

  .analysis-item {
    display: flex;
    gap: var(--space-2);
    font-size: var(--text-xs);
    margin-bottom: var(--space-1);
  }

  .analysis-label {
    color: var(--text-muted);
    min-width: 60px;
  }

  .analysis-value {
    color: var(--text-primary);
    font-family: var(--font-mono);
  }

  .memory-list {
    display: flex;
    flex-direction: column;
    gap: var(--space-2);
  }

  .memory-item {
    padding: var(--space-2);
    background: var(--surface-0);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
  }

  .memory-header {
    display: flex;
    gap: var(--space-2);
    align-items: center;
    margin-bottom: var(--space-1);
  }

  .memory-id {
    font-family: var(--font-mono);
    font-size: var(--text-xs);
    color: var(--glow-cyan);
  }

  .memory-date {
    font-family: var(--font-mono);
    font-size: var(--text-xs);
    color: var(--text-muted);
  }

  .memory-metrics {
    margin-left: auto;
    display: flex;
    gap: var(--space-2);
    font-size: var(--text-xs);
    font-family: var(--font-mono);
  }

  .tox { color: var(--glow-coral); }
  .nut { color: var(--glow-teal); }

  .memory-preview {
    font-size: var(--text-xs);
    color: var(--text-secondary);
    line-height: var(--leading-relaxed);
    margin-bottom: var(--space-1);
  }

  .memory-layers {
    font-size: var(--text-xs);
    color: var(--text-muted);
    font-family: var(--font-mono);
  }

  .synthesis-list {
    display: flex;
    flex-direction: column;
    gap: var(--space-1);
  }

  .synthesis-item {
    display: flex;
    gap: var(--space-2);
    align-items: center;
    padding: var(--space-1) var(--space-2);
    background: var(--surface-0);
    border-radius: var(--radius-sm);
    font-size: var(--text-xs);
  }

  .syn-id {
    font-family: var(--font-mono);
    color: var(--glow-cyan);
  }

  .syn-type {
    padding: 0 var(--space-1);
    border-radius: var(--radius-sm);
    text-transform: uppercase;
    font-size: 10px;
    font-weight: 500;
  }

  .syn-type.type-medicine { background: var(--glow-teal); color: var(--void-0); }
  .syn-type.type-material { background: var(--glow-amber); color: var(--void-0); }
  .syn-type.type-fuel { background: var(--glow-violet); color: var(--void-0); }
  .syn-type.type-toxin { background: var(--glow-coral); color: var(--void-0); }

  .syn-label {
    color: var(--text-primary);
  }
</style>
