<script lang="ts">
  import type { TemporalSynthesisReport } from '$lib/stores/spotify';
  import { exportToCSV } from '$lib/stores/spotify';

  let { report }: { report: TemporalSynthesisReport } = $props();

  const patternColors: Record<string, string> = {
    spiral: 'var(--glow-coral)',
    shift: 'var(--glow-amber)',
    stable: 'var(--glow-teal)',
    chaotic: 'var(--glow-violet)'
  };

  let patternColor = $derived(patternColors[report.dominant_pattern] || 'var(--text-muted)');

  function downloadCSV() {
    const csv = exportToCSV();
    if (!csv) return;

    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `spotify-analysis-${report.date_range.replace(/\s/g, '-')}.csv`;
    link.click();
    URL.revokeObjectURL(url);
  }
</script>

<section class="temporal-synthesis">
  <header>
    <div class="title-section">
      <h2>Temporal Synthesis</h2>
      <p class="date-range">{report.date_range}</p>
    </div>
    <button class="export-button" onclick={downloadCSV}>
      Export CSV
    </button>
  </header>

  <div class="summary-stats">
    <div class="stat">
      <span class="stat-value">{report.days_analyzed}</span>
      <span class="stat-label">Days Analyzed</span>
    </div>

    <div class="stat">
      <span
        class="stat-value pattern"
        style="--pattern-color: {patternColor}"
      >
        {report.dominant_pattern}
      </span>
      <span class="stat-label">Dominant Pattern</span>
    </div>

    <div class="stat">
      <span class="stat-value toxicity">{report.avg_toxicity.toFixed(1)}</span>
      <span class="stat-label">Avg Toxicity</span>
    </div>

    <div class="stat">
      <span class="stat-value nutrient">{report.avg_nutrient.toFixed(1)}</span>
      <span class="stat-label">Avg Nutrient</span>
    </div>
  </div>

  {#if report.crisis_periods.length > 0}
    <div class="crisis-periods">
      <h4>Crisis Periods</h4>
      <div class="crisis-list">
        {#each report.crisis_periods as date}
          <span class="crisis-date">{date}</span>
        {/each}
      </div>
    </div>
  {/if}

  {#if report.comfort_artists.length > 0}
    <div class="comfort-artists">
      <h4>Comfort Artists</h4>
      <div class="artist-list">
        {#each report.comfort_artists as artist}
          <span class="artist">{artist}</span>
        {/each}
      </div>
    </div>
  {/if}

  <div class="full-report">
    <h4>Analysis</h4>
    <div class="report-content">
      {#each report.full_report.split('\n\n') as paragraph}
        {#if paragraph.trim()}
          <p>{paragraph}</p>
        {/if}
      {/each}
    </div>
  </div>
</section>

<style>
  .temporal-synthesis {
    padding: var(--space-6);
    background: var(--surface-1);
    border: 1px solid var(--glow-teal);
    border-radius: var(--radius-lg);
    box-shadow: var(--shadow-glow-sm) var(--glow-teal);
  }

  header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: var(--space-6);
  }

  .title-section h2 {
    margin: 0 0 var(--space-1) 0;
    color: var(--text-primary);
  }

  .date-range {
    margin: 0;
    color: var(--text-muted);
    font-size: var(--text-sm);
  }

  .export-button {
    padding: var(--space-2) var(--space-4);
    background: var(--surface-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-secondary);
    font-size: var(--text-sm);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .export-button:hover {
    background: var(--surface-3);
    border-color: var(--glow-teal);
    color: var(--glow-teal);
  }

  .summary-stats {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
    gap: var(--space-4);
    padding: var(--space-5);
    background: var(--void-2);
    border-radius: var(--radius-md);
    margin-bottom: var(--space-6);
  }

  .stat {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: var(--space-1);
    text-align: center;
  }

  .stat-value {
    font-size: var(--text-2xl);
    font-weight: 600;
    color: var(--text-primary);
  }

  .stat-value.pattern {
    color: var(--pattern-color);
    text-transform: capitalize;
    font-size: var(--text-lg);
  }

  .stat-value.toxicity {
    color: var(--glow-coral);
  }

  .stat-value.nutrient {
    color: var(--glow-teal);
  }

  .stat-label {
    font-size: var(--text-xs);
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }

  .crisis-periods,
  .comfort-artists {
    margin-bottom: var(--space-5);
  }

  .crisis-periods h4,
  .comfort-artists h4,
  .full-report h4 {
    margin: 0 0 var(--space-3) 0;
    color: var(--text-secondary);
    font-size: var(--text-sm);
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }

  .crisis-periods h4 {
    color: var(--glow-coral);
  }

  .crisis-list,
  .artist-list {
    display: flex;
    flex-wrap: wrap;
    gap: var(--space-2);
  }

  .crisis-date {
    padding: var(--space-1) var(--space-3);
    background: rgba(248, 113, 113, 0.1);
    border: 1px solid var(--glow-coral);
    border-radius: var(--radius-sm);
    color: var(--glow-coral);
    font-size: var(--text-xs);
    font-family: var(--font-mono);
  }

  .artist {
    padding: var(--space-1) var(--space-3);
    background: rgba(45, 212, 191, 0.1);
    border: 1px solid var(--glow-teal);
    border-radius: var(--radius-sm);
    color: var(--glow-teal);
    font-size: var(--text-sm);
  }

  .full-report {
    padding-top: var(--space-4);
    border-top: 1px solid var(--border-subtle);
  }

  .report-content {
    color: var(--text-secondary);
    line-height: 1.7;
  }

  .report-content p {
    margin: 0 0 var(--space-4) 0;
  }

  .report-content p:last-child {
    margin-bottom: 0;
  }
</style>
