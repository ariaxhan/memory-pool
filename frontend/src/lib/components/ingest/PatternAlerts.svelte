<script lang="ts">
  interface PatternAnalysis {
    reinforcement: string[];
    contradiction: string[];
    evolution: string[];
    new_patterns: string[];
  }

  let {
    patterns
  }: {
    patterns: PatternAnalysis;
  } = $props();

  let hasAny = $derived(
    patterns.reinforcement.length > 0 ||
    patterns.contradiction.length > 0 ||
    patterns.evolution.length > 0 ||
    patterns.new_patterns.length > 0
  );
</script>

{#if hasAny}
  <div class="pattern-alerts">
    <h3 class="alerts-title">Pattern Analysis</h3>

    {#if patterns.reinforcement.length > 0}
      <div class="alert-section reinforcement">
        <div class="section-header">
          <span class="section-icon">+</span>
          <span class="section-title">Reinforcement</span>
        </div>
        <div class="section-content">
          {#each patterns.reinforcement as pattern}
            <p class="pattern-text">{pattern}</p>
          {/each}
        </div>
      </div>
    {/if}

    {#if patterns.contradiction.length > 0}
      <div class="alert-section contradiction">
        <div class="section-header">
          <span class="section-icon">!</span>
          <span class="section-title">Contradiction</span>
        </div>
        <div class="section-content">
          {#each patterns.contradiction as pattern}
            <p class="pattern-text">{pattern}</p>
          {/each}
        </div>
      </div>
    {/if}

    {#if patterns.evolution.length > 0}
      <div class="alert-section evolution">
        <div class="section-header">
          <span class="section-icon">~</span>
          <span class="section-title">Evolution</span>
        </div>
        <div class="section-content">
          {#each patterns.evolution as pattern}
            <p class="pattern-text">{pattern}</p>
          {/each}
        </div>
      </div>
    {/if}

    {#if patterns.new_patterns.length > 0}
      <div class="alert-section new-pattern">
        <div class="section-header">
          <span class="section-icon">*</span>
          <span class="section-title">New Patterns</span>
        </div>
        <div class="section-content">
          {#each patterns.new_patterns as pattern}
            <p class="pattern-text">{pattern}</p>
          {/each}
        </div>
      </div>
    {/if}
  </div>
{/if}

<style>
  .pattern-alerts {
    display: flex;
    flex-direction: column;
    gap: var(--space-4);
  }

  .alerts-title {
    font-size: var(--text-sm);
    font-weight: 500;
    color: var(--text-secondary);
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin: 0;
  }

  .alert-section {
    padding: var(--space-4);
    border-radius: var(--radius-md);
    border-left: 3px solid;
  }

  .alert-section.reinforcement {
    background: rgba(45, 212, 191, 0.05);
    border-left-color: var(--glow-teal);
  }

  .alert-section.contradiction {
    background: rgba(244, 114, 94, 0.05);
    border-left-color: var(--glow-coral);
  }

  .alert-section.evolution {
    background: rgba(251, 191, 36, 0.05);
    border-left-color: var(--glow-amber);
  }

  .alert-section.new-pattern {
    background: rgba(167, 139, 250, 0.05);
    border-left-color: var(--glow-violet);
  }

  .section-header {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    margin-bottom: var(--space-3);
  }

  .section-icon {
    width: 20px;
    height: 20px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 50%;
    font-size: var(--text-xs);
    font-weight: bold;
  }

  .reinforcement .section-icon {
    background: var(--glow-teal);
    color: var(--void-0);
  }

  .contradiction .section-icon {
    background: var(--glow-coral);
    color: var(--void-0);
  }

  .evolution .section-icon {
    background: var(--glow-amber);
    color: var(--void-0);
  }

  .new-pattern .section-icon {
    background: var(--glow-violet);
    color: var(--void-0);
  }

  .section-title {
    font-size: var(--text-sm);
    font-weight: 500;
  }

  .reinforcement .section-title {
    color: var(--glow-teal);
  }

  .contradiction .section-title {
    color: var(--glow-coral);
  }

  .evolution .section-title {
    color: var(--glow-amber);
  }

  .new-pattern .section-title {
    color: var(--glow-violet);
  }

  .section-content {
    display: flex;
    flex-direction: column;
    gap: var(--space-2);
  }

  .pattern-text {
    margin: 0;
    font-size: var(--text-sm);
    color: var(--text-primary);
    line-height: 1.5;
  }
</style>
