<script lang="ts">
  import type { BatchSynthesis } from '$lib/stores/vision';

  let {
    synthesis
  }: {
    synthesis: BatchSynthesis;
  } = $props();

  const topTags = $derived(() => {
    const entries = Object.entries(synthesis.tag_frequency);
    return entries
      .sort((a, b) => b[1] - a[1])
      .slice(0, 10);
  });

  const socialPercent = $derived(
    Math.round((1 - synthesis.solo_ratio) * 100)
  );

  const soloPercent = $derived(
    Math.round(synthesis.solo_ratio * 100)
  );
</script>

<div class="synthesis-report">
  <div class="report-header">
    <h2>Batch Synthesis Report</h2>
    <p class="meta">
      {synthesis.image_count} images analyzed
      {#if synthesis.date_range}
        <span class="separator">|</span>
        <span class="date-range">{synthesis.date_range}</span>
      {/if}
    </p>
  </div>

  <div class="stats-grid">
    <div class="stat-card">
      <h4>Social/Solo Balance</h4>
      <div class="balance-bar">
        <div class="balance-fill social" style="width: {socialPercent}%"></div>
        <div class="balance-fill solo" style="width: {soloPercent}%"></div>
      </div>
      <div class="balance-labels">
        <span class="social-label">{socialPercent}% with others</span>
        <span class="solo-label">{soloPercent}% solo</span>
      </div>
    </div>

    <div class="stat-card">
      <h4>Top Tags</h4>
      <div class="tag-cloud">
        {#each topTags() as [tag, count]}
          <span class="tag" title="{count} occurrences">
            {tag}
            <span class="count">{count}</span>
          </span>
        {/each}
      </div>
    </div>
  </div>

  <div class="sections">
    {#if synthesis.temporal_analysis}
      <section class="analysis-section">
        <h3>Temporal Patterns</h3>
        <p>{synthesis.temporal_analysis}</p>
      </section>
    {/if}

    {#if synthesis.attention_map}
      <section class="analysis-section">
        <h3>Attention Mapping</h3>
        <p>{synthesis.attention_map}</p>
      </section>
    {/if}

    {#if synthesis.social_analysis}
      <section class="analysis-section">
        <h3>Connection Patterns</h3>
        <p>{synthesis.social_analysis}</p>
      </section>
    {/if}

    {#if synthesis.emotional_arc}
      <section class="analysis-section">
        <h3>Emotional Arc</h3>
        <p>{synthesis.emotional_arc}</p>
      </section>
    {/if}

    {#if synthesis.synthesis_report}
      <section class="analysis-section main-synthesis">
        <h3>Full Synthesis</h3>
        <div class="synthesis-text">
          {#each synthesis.synthesis_report.split('\n\n') as paragraph}
            <p>{paragraph}</p>
          {/each}
        </div>
      </section>
    {/if}
  </div>

  <p class="generated-at">
    Generated: {new Date(synthesis.generated_at).toLocaleString()}
  </p>
</div>

<style>
  .synthesis-report {
    padding: var(--space-6);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-lg);
  }

  .report-header {
    margin-bottom: var(--space-6);
    padding-bottom: var(--space-4);
    border-bottom: 1px solid var(--border-subtle);
  }

  .report-header h2 {
    font-size: var(--text-xl);
    color: var(--glow-cyan);
    margin: 0 0 var(--space-2) 0;
  }

  .meta {
    font-size: var(--text-sm);
    color: var(--text-secondary);
    margin: 0;
  }

  .separator {
    margin: 0 var(--space-2);
    color: var(--text-ghost);
  }

  .date-range {
    font-family: var(--font-mono);
  }

  .stats-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
    gap: var(--space-4);
    margin-bottom: var(--space-6);
  }

  .stat-card {
    padding: var(--space-4);
    background: var(--surface-0);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
  }

  .stat-card h4 {
    font-size: var(--text-xs);
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
    color: var(--text-muted);
    margin: 0 0 var(--space-3) 0;
  }

  .balance-bar {
    display: flex;
    height: 8px;
    background: var(--void-2);
    border-radius: 4px;
    overflow: hidden;
    margin-bottom: var(--space-2);
  }

  .balance-fill {
    transition: width 0.5s var(--ease-water);
  }

  .balance-fill.social {
    background: var(--glow-violet);
  }

  .balance-fill.solo {
    background: var(--glow-cyan);
  }

  .balance-labels {
    display: flex;
    justify-content: space-between;
    font-size: var(--text-xs);
  }

  .social-label {
    color: var(--glow-violet);
  }

  .solo-label {
    color: var(--glow-cyan);
  }

  .tag-cloud {
    display: flex;
    flex-wrap: wrap;
    gap: var(--space-2);
  }

  .tag {
    display: inline-flex;
    align-items: center;
    gap: var(--space-1);
    padding: var(--space-1) var(--space-2);
    background: var(--void-2);
    border-radius: var(--radius-sm);
    font-size: var(--text-xs);
    color: var(--text-secondary);
    cursor: default;
  }

  .tag .count {
    color: var(--glow-cyan);
    font-family: var(--font-mono);
    font-size: 10px;
  }

  .sections {
    display: flex;
    flex-direction: column;
    gap: var(--space-5);
  }

  .analysis-section {
    padding: var(--space-4);
    background: var(--surface-0);
    border-left: 3px solid var(--border-visible);
    border-radius: 0 var(--radius-md) var(--radius-md) 0;
  }

  .analysis-section h3 {
    font-size: var(--text-sm);
    color: var(--text-primary);
    margin: 0 0 var(--space-3) 0;
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
  }

  .analysis-section p {
    font-size: var(--text-sm);
    color: var(--text-secondary);
    line-height: 1.7;
    margin: 0;
  }

  .main-synthesis {
    border-left-color: var(--glow-cyan);
    background: rgba(92, 207, 230, 0.03);
  }

  .main-synthesis h3 {
    color: var(--glow-cyan);
  }

  .synthesis-text p {
    margin-bottom: var(--space-3);
  }

  .synthesis-text p:last-child {
    margin-bottom: 0;
  }

  .generated-at {
    margin-top: var(--space-6);
    padding-top: var(--space-4);
    border-top: 1px solid var(--border-subtle);
    font-size: var(--text-xs);
    color: var(--text-ghost);
    text-align: right;
  }
</style>
