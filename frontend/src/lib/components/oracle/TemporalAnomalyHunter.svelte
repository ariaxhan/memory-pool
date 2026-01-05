<script lang="ts">
  import OracleResponse from './OracleResponse.svelte';
  import {
    oracleStats,
    oracleResponse,
    oracleLoading,
    oracleError,
    runTemporalAnalysis,
    ORACLE_MODES
  } from '$lib/stores/oracle';
  import type { MonthlyHeatmap, TemporalGap } from '$lib/stores/oracle';

  const modeConfig = ORACLE_MODES.find((m) => m.id === 'temporal')!;

  let selectedYear = $state<number | null>(null);
  let selectedMonth = $state<number | null>(null);

  const monthNames = [
    'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
    'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'
  ];

  // Get unique years from heatmap data
  let years = $derived(
    $oracleStats?.monthly_heatmap
      ? [...new Set($oracleStats.monthly_heatmap.map((m) => m.year))].sort((a, b) => b - a)
      : []
  );

  // Group heatmap by year for display
  let heatmapByYear = $derived(() => {
    if (!$oracleStats?.monthly_heatmap) return new Map<number, MonthlyHeatmap[]>();

    const grouped = new Map<number, MonthlyHeatmap[]>();
    for (const entry of $oracleStats.monthly_heatmap) {
      if (!grouped.has(entry.year)) {
        grouped.set(entry.year, []);
      }
      grouped.get(entry.year)!.push(entry);
    }
    return grouped;
  });

  // Get max count for color scaling
  let maxCount = $derived(
    $oracleStats?.monthly_heatmap
      ? Math.max(...$oracleStats.monthly_heatmap.map((m) => m.count))
      : 1
  );

  // Check if a month is a gap
  function isGap(year: number, month: number): boolean {
    return (
      $oracleStats?.temporal_gaps?.some((g) => g.year === year && g.month === month) || false
    );
  }

  // Get gap info for a month
  function getGapInfo(year: number, month: number): TemporalGap | undefined {
    return $oracleStats?.temporal_gaps?.find((g) => g.year === year && g.month === month);
  }

  // Get count for a specific month
  function getMonthData(year: number, month: number): MonthlyHeatmap | undefined {
    return $oracleStats?.monthly_heatmap?.find((m) => m.year === year && m.month === month);
  }

  // Calculate cell color based on count
  function getCellColor(count: number): string {
    if (count === 0) return 'var(--void-1)';
    const intensity = count / maxCount;
    if (intensity < 0.2) return 'var(--void-3)';
    if (intensity < 0.4) return 'var(--void-4)';
    if (intensity < 0.6) return 'var(--void-5)';
    if (intensity < 0.8) return 'rgba(92, 207, 230, 0.3)';
    return 'rgba(92, 207, 230, 0.5)';
  }

  function handleCellClick(year: number, month: number) {
    selectedYear = year;
    selectedMonth = month;
  }

  async function handleAnalyze() {
    if (selectedYear && selectedMonth) {
      await runTemporalAnalysis(selectedYear, selectedMonth);
    }
  }
</script>

<div class="temporal-hunter">
  <div class="hunter-controls">
    <p class="mystical-intro">✦ The river of time reveals its voids ✦</p>
    <p class="section-desc">Select a moment to peer into the darkness between memories</p>
  </div>

  <!-- Calendar Heatmap -->
  <div class="heatmap-container">
    {#each years.slice(0, 8) as year}
      <div class="year-row">
        <span class="year-label mono">{year}</span>
        <div class="months-grid">
          {#each Array(12) as _, monthIdx}
            {@const monthNum = monthIdx + 1}
            {@const data = getMonthData(year, monthNum)}
            {@const gap = isGap(year, monthNum)}
            {@const count = data?.count || 0}
            <button
              class="month-cell"
              class:gap
              class:selected={selectedYear === year && selectedMonth === monthNum}
              class:empty={count === 0}
              style="background: {getCellColor(count)}"
              title="{monthNames[monthIdx]} {year}: {count} entries{gap ? ' (GAP)' : ''}"
              onclick={() => handleCellClick(year, monthNum)}
            >
              {#if gap}
                <span class="gap-marker">!</span>
              {:else if count > 0}
                <span class="count-text">{count}</span>
              {/if}
            </button>
          {/each}
        </div>
      </div>
    {/each}

    <!-- Month labels -->
    <div class="month-labels">
      <span class="year-placeholder"></span>
      <div class="labels-grid">
        {#each monthNames as name}
          <span class="month-label mono">{name}</span>
        {/each}
      </div>
    </div>
  </div>

  <!-- Selected month info -->
  {#if selectedYear && selectedMonth}
    {@const data = getMonthData(selectedYear, selectedMonth)}
    {@const gapInfo = getGapInfo(selectedYear, selectedMonth)}
    <div class="selection-panel">
      <div class="selection-header">
        <h4 class="selection-title">
          {monthNames[selectedMonth - 1]} {selectedYear}
          {#if gapInfo}
            <span class="gap-badge">GAP</span>
          {/if}
        </h4>
        <button
          class="analyze-btn"
          onclick={handleAnalyze}
          disabled={$oracleLoading}
        >
          {$oracleLoading ? 'Analyzing...' : 'Investigate'}
        </button>
      </div>

      <div class="selection-stats">
        <div class="stat">
          <span class="stat-label mono">Entries</span>
          <span class="stat-value">{data?.count || 0}</span>
        </div>
        {#if data?.avg_toxicity !== null && data?.avg_toxicity !== undefined}
          <div class="stat">
            <span class="stat-label mono">Avg Toxicity</span>
            <span class="stat-value" style="color: var(--toxicity-{Math.round(data.avg_toxicity)})">
              {data.avg_toxicity.toFixed(1)}
            </span>
          </div>
        {/if}
        {#if data?.avg_nutrient !== null && data?.avg_nutrient !== undefined}
          <div class="stat">
            <span class="stat-label mono">Avg Nutrient</span>
            <span class="stat-value" style="color: var(--nutrient-{Math.round(data.avg_nutrient)})">
              {data.avg_nutrient.toFixed(1)}
            </span>
          </div>
        {/if}
        {#if gapInfo}
          <div class="stat">
            <span class="stat-label mono">Before Tox</span>
            <span class="stat-value">
              {gapInfo.before_toxicity?.toFixed(1) || 'N/A'}
            </span>
          </div>
          <div class="stat">
            <span class="stat-label mono">After Tox</span>
            <span class="stat-value">
              {gapInfo.after_toxicity?.toFixed(1) || 'N/A'}
            </span>
          </div>
        {/if}
      </div>
    </div>
  {/if}

  <!-- Gap list -->
  {#if $oracleStats?.temporal_gaps && $oracleStats.temporal_gaps.length > 0}
    <div class="gaps-section">
      <h4 class="gaps-title">Detected Gaps</h4>
      <div class="gaps-list">
        {#each $oracleStats.temporal_gaps.slice(0, 10) as gap}
          <button
            class="gap-item"
            class:selected={selectedYear === gap.year && selectedMonth === gap.month}
            onclick={() => handleCellClick(gap.year, gap.month)}
          >
            <span class="gap-period mono">
              {monthNames[gap.month - 1]} {gap.year}
            </span>
            <span class="gap-count mono">{gap.count} entries</span>
            {#if gap.before_toxicity !== null && gap.after_toxicity !== null}
              {@const delta = gap.after_toxicity - gap.before_toxicity}
              <span class="gap-delta mono" class:positive={delta < 0} class:negative={delta > 0}>
                {delta > 0 ? '+' : ''}{delta.toFixed(1)} tox
              </span>
            {/if}
          </button>
        {/each}
      </div>
    </div>
  {/if}

  <!-- Analysis Result -->
  <div class="response-section">
    <OracleResponse
      response={$oracleResponse}
      loading={$oracleLoading}
      error={$oracleError}
      {modeConfig}
    />
  </div>
</div>

<style>
  .temporal-hunter {
    display: flex;
    flex-direction: column;
    gap: var(--space-6);
  }

  .hunter-controls {
    margin-bottom: var(--space-4);
    text-align: center;
  }

  .mystical-intro {
    font-size: var(--text-lg);
    color: var(--glow-coral);
    margin: 0 0 var(--space-2);
    letter-spacing: var(--tracking-wide);
    text-shadow: 0 0 12px var(--glow-coral);
  }

  .section-desc {
    font-size: var(--text-sm);
    color: var(--text-muted);
    font-style: italic;
    margin: 0;
  }

  /* Heatmap */
  .heatmap-container {
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    padding: var(--space-4);
    overflow-x: auto;
  }

  .year-row {
    display: flex;
    align-items: center;
    gap: var(--space-3);
    margin-bottom: var(--space-2);
  }

  .year-label {
    font-size: var(--text-xs);
    color: var(--text-muted);
    width: 40px;
    flex-shrink: 0;
    text-align: right;
  }

  .months-grid {
    display: grid;
    grid-template-columns: repeat(12, 1fr);
    gap: var(--space-1);
    flex: 1;
  }

  .month-cell {
    aspect-ratio: 1;
    min-width: 32px;
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: var(--text-xs);
    font-family: var(--font-mono);
    color: var(--text-muted);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
    position: relative;
  }

  .month-cell:hover {
    border-color: var(--glow-cyan);
    transform: scale(1.1);
    z-index: 1;
  }

  .month-cell.selected {
    border-color: var(--glow-cyan);
    box-shadow: 0 0 8px rgba(92, 207, 230, 0.3);
  }

  .month-cell.gap {
    border-color: var(--glow-coral);
    background: rgba(232, 90, 90, 0.1) !important;
  }

  .month-cell.gap:hover {
    border-color: var(--glow-coral);
    box-shadow: 0 0 8px rgba(232, 90, 90, 0.3);
  }

  .month-cell.empty {
    opacity: 0.5;
  }

  .gap-marker {
    color: var(--glow-coral);
    font-weight: 600;
  }

  .count-text {
    color: var(--text-secondary);
  }

  .month-labels {
    display: flex;
    align-items: center;
    gap: var(--space-3);
    margin-top: var(--space-2);
    padding-top: var(--space-2);
    border-top: 1px solid var(--border-subtle);
  }

  .year-placeholder {
    width: 40px;
    flex-shrink: 0;
  }

  .labels-grid {
    display: grid;
    grid-template-columns: repeat(12, 1fr);
    gap: var(--space-1);
    flex: 1;
  }

  .month-label {
    font-size: var(--text-xs);
    color: var(--text-ghost);
    text-align: center;
  }

  /* Selection panel */
  .selection-panel {
    background: var(--void-2);
    border: 1px solid var(--glow-cyan);
    border-radius: var(--radius-md);
    padding: var(--space-4);
  }

  .selection-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: var(--space-4);
  }

  .selection-title {
    font-size: var(--text-base);
    font-weight: 500;
    color: var(--text-primary);
    margin: 0;
    display: flex;
    align-items: center;
    gap: var(--space-2);
  }

  .gap-badge {
    font-size: var(--text-xs);
    font-family: var(--font-mono);
    font-weight: 600;
    color: var(--glow-coral);
    background: rgba(232, 90, 90, 0.1);
    padding: var(--space-1) var(--space-2);
    border-radius: var(--radius-sm);
  }

  .analyze-btn {
    padding: var(--space-2) var(--space-4);
    background: var(--surface-2);
    border: 1px solid var(--glow-cyan);
    border-radius: var(--radius-md);
    color: var(--glow-cyan);
    font-size: var(--text-sm);
    font-weight: 500;
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .analyze-btn:hover:not(:disabled) {
    background: rgba(92, 207, 230, 0.1);
  }

  .analyze-btn:disabled {
    opacity: 0.4;
    cursor: not-allowed;
  }

  .selection-stats {
    display: flex;
    gap: var(--space-6);
    flex-wrap: wrap;
  }

  .stat {
    display: flex;
    flex-direction: column;
    gap: var(--space-1);
  }

  .stat-label {
    font-size: var(--text-xs);
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
  }

  .stat-value {
    font-size: var(--text-lg);
    font-weight: 500;
    color: var(--text-primary);
  }

  /* Gaps section */
  .gaps-section {
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    padding: var(--space-4);
  }

  .gaps-title {
    font-size: var(--text-sm);
    font-weight: 500;
    color: var(--text-secondary);
    margin: 0 0 var(--space-3);
  }

  .gaps-list {
    display: flex;
    flex-wrap: wrap;
    gap: var(--space-2);
  }

  .gap-item {
    display: flex;
    align-items: center;
    gap: var(--space-3);
    padding: var(--space-2) var(--space-3);
    background: var(--void-3);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .gap-item:hover {
    border-color: var(--glow-coral);
    background: rgba(232, 90, 90, 0.05);
  }

  .gap-item.selected {
    border-color: var(--glow-coral);
    background: rgba(232, 90, 90, 0.1);
  }

  .gap-period {
    font-size: var(--text-xs);
    color: var(--text-primary);
  }

  .gap-count {
    font-size: var(--text-xs);
    color: var(--text-muted);
  }

  .gap-delta {
    font-size: var(--text-xs);
  }

  .gap-delta.positive {
    color: var(--glow-teal);
  }

  .gap-delta.negative {
    color: var(--glow-coral);
  }

  .response-section {
    margin-top: var(--space-4);
  }

  .mono {
    font-family: var(--font-mono);
  }

  @media (max-width: 768px) {
    .month-cell {
      min-width: 24px;
    }

    .selection-stats {
      gap: var(--space-4);
    }
  }
</style>
