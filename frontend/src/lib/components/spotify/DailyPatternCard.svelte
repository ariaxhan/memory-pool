<script lang="ts">
  import type { DailyAnalysis } from '$lib/stores/spotify';

  let { analysis }: { analysis: DailyAnalysis } = $props();

  const patternColors: Record<string, string> = {
    spiral: 'var(--glow-coral)',
    shift: 'var(--glow-amber)',
    stable: 'var(--glow-teal)',
    chaotic: 'var(--glow-violet)'
  };

  let patternColor = $derived(patternColors[analysis.regulation_pattern] || 'var(--text-muted)');

  function formatDate(dateStr: string): string {
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-US', {
      weekday: 'short',
      month: 'short',
      day: 'numeric'
    });
  }
</script>

<article class="daily-card">
  <header>
    <time datetime={analysis.date}>{formatDate(analysis.date)}</time>
    <span
      class="pattern-badge"
      style="--pattern-color: {patternColor}"
    >
      {analysis.regulation_pattern}
    </span>
  </header>

  <p class="emotional-state">{analysis.emotional_state}</p>

  <div class="metrics">
    <div class="metric">
      <span class="metric-label">Toxicity</span>
      <div class="metric-bar">
        <div
          class="metric-fill toxicity"
          style="width: {(analysis.toxicity / 5) * 100}%"
        ></div>
      </div>
      <span class="metric-value">{analysis.toxicity}/5</span>
    </div>

    <div class="metric">
      <span class="metric-label">Nutrient</span>
      <div class="metric-bar">
        <div
          class="metric-fill nutrient"
          style="width: {(analysis.nutrient_density / 5) * 100}%"
        ></div>
      </div>
      <span class="metric-value">{analysis.nutrient_density}/5</span>
    </div>
  </div>

  <div class="listening-stats">
    <span>{analysis.raw_metrics.track_count} tracks</span>
    <span class="separator">|</span>
    <span>{analysis.raw_metrics.total_minutes.toFixed(0)} min</span>
    {#if analysis.raw_metrics.avg_valence !== null}
      <span class="separator">|</span>
      <span>valence {(analysis.raw_metrics.avg_valence * 100).toFixed(0)}%</span>
    {/if}
  </div>

  <p class="top-artist">
    Top: {analysis.raw_metrics.top_artist}
    {#if analysis.raw_metrics.repeat_count > 1}
      <span class="repeat">
        ({analysis.raw_metrics.top_track} x{analysis.raw_metrics.repeat_count})
      </span>
    {/if}
  </p>

  <p class="synthesis">{analysis.synthesis}</p>

  <div class="tags">
    {#each analysis.tags as tag}
      <span class="tag">{tag}</span>
    {/each}
  </div>
</article>

<style>
  .daily-card {
    padding: var(--space-5);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-lg);
    transition: border-color var(--duration-normal) var(--ease-water);
  }

  .daily-card:hover {
    border-color: var(--border-visible);
  }

  header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: var(--space-3);
  }

  time {
    font-size: var(--text-sm);
    color: var(--text-secondary);
  }

  .pattern-badge {
    padding: var(--space-1) var(--space-2);
    background: color-mix(in srgb, var(--pattern-color) 15%, transparent);
    border: 1px solid var(--pattern-color);
    border-radius: var(--radius-sm);
    color: var(--pattern-color);
    font-size: var(--text-xs);
    font-weight: 500;
    text-transform: uppercase;
  }

  .emotional-state {
    margin-bottom: var(--space-3);
    color: var(--text-primary);
    font-weight: 500;
  }

  .metrics {
    display: flex;
    flex-direction: column;
    gap: var(--space-2);
    margin-bottom: var(--space-3);
  }

  .metric {
    display: flex;
    align-items: center;
    gap: var(--space-2);
  }

  .metric-label {
    width: 60px;
    font-size: var(--text-xs);
    color: var(--text-muted);
  }

  .metric-bar {
    flex: 1;
    height: 4px;
    background: var(--void-3);
    border-radius: var(--radius-full);
    overflow: hidden;
  }

  .metric-fill {
    height: 100%;
    border-radius: var(--radius-full);
    transition: width var(--duration-normal) var(--ease-water);
  }

  .metric-fill.toxicity {
    background: linear-gradient(90deg, var(--glow-amber), var(--glow-coral));
  }

  .metric-fill.nutrient {
    background: linear-gradient(90deg, var(--glow-cyan), var(--glow-teal));
  }

  .metric-value {
    width: 30px;
    font-size: var(--text-xs);
    color: var(--text-muted);
    text-align: right;
  }

  .listening-stats {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    margin-bottom: var(--space-2);
    font-size: var(--text-xs);
    color: var(--text-muted);
    font-family: var(--font-mono);
  }

  .separator {
    color: var(--border-subtle);
  }

  .top-artist {
    margin-bottom: var(--space-3);
    font-size: var(--text-sm);
    color: var(--text-secondary);
  }

  .repeat {
    color: var(--text-muted);
    font-size: var(--text-xs);
  }

  .synthesis {
    margin-bottom: var(--space-3);
    font-size: var(--text-sm);
    color: var(--text-secondary);
    line-height: 1.5;
  }

  .tags {
    display: flex;
    flex-wrap: wrap;
    gap: var(--space-1);
  }

  .tag {
    padding: var(--space-1) var(--space-2);
    background: var(--void-2);
    border-radius: var(--radius-sm);
    font-size: var(--text-xs);
    color: var(--text-muted);
  }
</style>
