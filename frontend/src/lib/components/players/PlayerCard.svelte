<script lang="ts">
  let {
    player
  }: {
    player: any;
  } = $props();
</script>

<article class="player-card">
  <div class="card-header">
    <span class="player-id mono">{player.id}</span>
    {#if player.domain}
      <span class="domain-badge">{player.domain}</span>
    {/if}
  </div>

  <h3 class="player-name">{player.name}</h3>

  {#if player.bio}
    <p class="player-bio">{player.bio}</p>
  {/if}

  <div class="stats">
    {#if player.sparks_count !== undefined}
      <div class="stat">
        <span class="stat-label">Sparks</span>
        <span class="stat-value">{player.sparks_count}</span>
      </div>
    {/if}
    {#if player.shipped_count !== undefined}
      <div class="stat">
        <span class="stat-label">Shipped</span>
        <span class="stat-value">{player.shipped_count}</span>
      </div>
    {/if}
  </div>

  {#if player.current_work}
    <div class="current-work">
      <h4>Current Work</h4>
      <p>{player.current_work}</p>
    </div>
  {/if}
</article>

<style>
  .player-card {
    padding: var(--space-4);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    transition: all var(--duration-normal) var(--ease-water);
  }

  .player-card:hover {
    background: var(--surface-2);
    border-color: var(--border-visible);
  }

  .card-header {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    margin-bottom: var(--space-3);
  }

  .player-id {
    font-size: var(--text-xs);
    color: var(--glow-cyan);
  }

  .domain-badge {
    font-size: 10px;
    padding: 3px 8px;
    background: color-mix(in srgb, var(--glow-purple) 15%, transparent);
    border: 1px solid color-mix(in srgb, var(--glow-purple) 30%, transparent);
    border-radius: var(--radius-sm);
    color: var(--glow-purple);
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }

  .player-name {
    font-size: var(--text-lg);
    font-weight: 500;
    color: var(--text-primary);
    margin: 0 0 var(--space-2) 0;
  }

  .player-bio {
    font-size: var(--text-sm);
    color: var(--text-secondary);
    line-height: var(--leading-relaxed);
    margin-bottom: var(--space-3);
  }

  .stats {
    display: flex;
    gap: var(--space-4);
    margin-bottom: var(--space-3);
    padding: var(--space-3);
    background: var(--surface-2);
    border-radius: var(--radius-sm);
  }

  .stat {
    display: flex;
    flex-direction: column;
    gap: var(--space-1);
  }

  .stat-label {
    font-size: 10px;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }

  .stat-value {
    font-size: var(--text-xl);
    font-weight: 600;
    color: var(--glow-cyan);
  }

  .current-work {
    padding-top: var(--space-3);
    border-top: 1px solid var(--border-subtle);
  }

  .current-work h4 {
    font-size: var(--text-xs);
    font-weight: 600;
    color: var(--glow-amber);
    margin: 0 0 var(--space-2) 0;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }

  .current-work p {
    font-size: var(--text-sm);
    color: var(--text-secondary);
    line-height: var(--leading-relaxed);
    margin: 0;
  }
</style>
