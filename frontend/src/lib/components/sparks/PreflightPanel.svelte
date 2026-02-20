<script lang="ts">
  let {
    preflight
  }: {
    preflight: any;
  } = $props();

  const verdictColors: Record<string, string> = {
    proceed: 'var(--glow-teal)',
    pivot: 'var(--glow-amber)',
    research: 'var(--glow-cyan)',
    kill: 'var(--glow-coral)'
  };

  const verdictColor = $derived(verdictColors[preflight.verdict] || verdictColors.research);
</script>

<div class="preflight-panel">
  <div class="panel-header">
    <h3>Pre-flight Challenge</h3>
    <span
      class="verdict-badge"
      style="--verdict-color: {verdictColor}"
    >
      {preflight.verdict}
    </span>
  </div>

  {#if preflight.challenge}
    <div class="challenge-section">
      <h4>Challenge</h4>
      <p>{preflight.challenge}</p>
    </div>
  {/if}

  {#if preflight.reasoning}
    <div class="reasoning-section">
      <h4>Reasoning</h4>
      <p>{preflight.reasoning}</p>
    </div>
  {/if}

  {#if preflight.risks && preflight.risks.length > 0}
    <div class="risks-section">
      <h4>Risks Identified</h4>
      <ul>
        {#each preflight.risks as risk}
          <li>{risk}</li>
        {/each}
      </ul>
    </div>
  {/if}

  {#if preflight.alternatives && preflight.alternatives.length > 0}
    <div class="alternatives-section">
      <h4>Alternatives</h4>
      <ul>
        {#each preflight.alternatives as alt}
          <li>{alt}</li>
        {/each}
      </ul>
    </div>
  {/if}

  {#if preflight.next_steps}
    <div class="next-steps-section">
      <h4>Next Steps</h4>
      <p>{preflight.next_steps}</p>
    </div>
  {/if}
</div>

<style>
  .preflight-panel {
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    padding: var(--space-5);
    margin-top: var(--space-4);
  }

  .panel-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: var(--space-4);
    padding-bottom: var(--space-3);
    border-bottom: 1px solid var(--border-subtle);
  }

  .panel-header h3 {
    font-size: var(--text-lg);
    font-weight: 500;
    color: var(--text-primary);
    margin: 0;
  }

  .verdict-badge {
    font-size: var(--text-sm);
    padding: 6px 16px;
    background: color-mix(in srgb, var(--verdict-color) 20%, transparent);
    border: 2px solid var(--verdict-color);
    border-radius: var(--radius-md);
    color: var(--verdict-color);
    text-transform: uppercase;
    letter-spacing: 1px;
    font-weight: 600;
    box-shadow: var(--shadow-glow-sm) var(--verdict-color);
  }

  .challenge-section,
  .reasoning-section,
  .risks-section,
  .alternatives-section,
  .next-steps-section {
    margin-bottom: var(--space-4);
  }

  .challenge-section:last-child,
  .reasoning-section:last-child,
  .risks-section:last-child,
  .alternatives-section:last-child,
  .next-steps-section:last-child {
    margin-bottom: 0;
  }

  h4 {
    font-size: var(--text-sm);
    font-weight: 600;
    color: var(--glow-amber);
    margin: 0 0 var(--space-2) 0;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }

  p {
    font-size: var(--text-sm);
    color: var(--text-secondary);
    line-height: var(--leading-relaxed);
    margin: 0;
  }

  ul {
    margin: 0;
    padding-left: var(--space-5);
    font-size: var(--text-sm);
    color: var(--text-secondary);
    line-height: var(--leading-relaxed);
  }

  li {
    margin-bottom: var(--space-1);
  }

  li:last-child {
    margin-bottom: 0;
  }

  .challenge-section p {
    font-size: var(--text-base);
    color: var(--text-primary);
    font-weight: 500;
  }
</style>
