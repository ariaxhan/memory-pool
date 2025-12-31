<script lang="ts">
  import type { SynthesisStats } from '$lib/utils/synthesisAnalytics';
  import { getSynthesisIcon, getSynthesisColor } from '$lib/utils/format';

  let { stats, onFilterBySource, onFilterByKeyword }: {
    stats: SynthesisStats;
    onFilterBySource?: (sourceId: string) => void;
    onFilterByKeyword?: (keyword: string) => void;
  } = $props();

  function getTypeIcon(type: string): string {
    return getSynthesisIcon(type);
  }

  function getTypeColor(type: string): string {
    return getSynthesisColor(type);
  }
</script>

<div class="insights-panel">
  <!-- Overview Stats -->
  <div class="stat-grid">
    <div class="stat-card">
      <div class="stat-value">{stats.total}</div>
      <div class="stat-label">Total Syntheses</div>
    </div>
    
    {#each Object.entries(stats.byType) as [type, count]}
      <div class="stat-card" style="--type-color: {getTypeColor(type)}">
        <div class="stat-icon">{getTypeIcon(type)}</div>
        <div class="stat-value">{count}</div>
        <div class="stat-label">{type}</div>
        <div class="stat-sublabel">
          avg {stats.avgConcentrationByType[type]?.toFixed(1) || 0}/5
        </div>
      </div>
    {/each}
  </div>

  <!-- Key Insights -->
  <div class="insights-grid">
    <!-- Danger Zones -->
    {#if stats.dangerZones.length > 0}
      <div class="insight-section danger-zone">
        <h3>
          <span class="section-icon">⚠️</span>
          Danger Zones
        </h3>
        <p class="section-description">High-concentration toxins requiring attention</p>
        <div class="insight-list">
          {#each stats.dangerZones as toxin}
            <div class="insight-item">
              <div class="insight-header">
                <span class="insight-label">{toxin.label}</span>
                <span class="concentration-badge">
                  {toxin.concentration}/5
                </span>
              </div>
              <p class="insight-description">{toxin.description}</p>
              <div class="insight-meta">
                <span class="source-count">
                  {toxin.derived_from.split(/[,|]/).length} sources
                </span>
              </div>
            </div>
          {/each}
        </div>
      </div>
    {/if}

    <!-- Medicine Cabinet -->
    {#if stats.medicineCabinet.length > 0}
      <div class="insight-section medicine-cabinet">
        <h3>
          <span class="section-icon">✦</span>
          Medicine Cabinet
        </h3>
        <p class="section-description">Potent medicines ready for use</p>
        <div class="insight-list">
          {#each stats.medicineCabinet as medicine}
            <div class="insight-item">
              <div class="insight-header">
                <span class="insight-label">{medicine.label}</span>
                <span class="concentration-badge medicine">
                  {medicine.concentration}/5
                </span>
              </div>
              <p class="insight-description">{medicine.description}</p>
              <p class="insight-application">{medicine.application}</p>
            </div>
          {/each}
        </div>
      </div>
    {/if}

    <!-- Pattern Echoes -->
    {#if stats.patternEchoes.length > 0}
      <div class="insight-section pattern-echoes">
        <h3>
          <span class="section-icon">◈</span>
          Pattern Echoes
        </h3>
        <p class="section-description">Recurring themes across your syntheses</p>
        <div class="echo-grid">
          {#each stats.patternEchoes.slice(0, 6) as echo}
            <button
              class="echo-chip"
              onclick={() => onFilterByKeyword?.(echo.keyword)}
            >
              <span class="echo-keyword">{echo.keyword}</span>
              <span class="echo-count">{echo.count}</span>
            </button>
          {/each}
        </div>
      </div>
    {/if}

    <!-- Source Fertility -->
    {#if stats.sourceFertility.length > 0}
      <div class="insight-section source-fertility">
        <h3>
          <span class="section-icon">◆</span>
          Source Fertility
        </h3>
        <p class="section-description">Most productive memory matter</p>
        <div class="fertility-list">
          {#each stats.sourceFertility.slice(0, 5) as source}
            <button
              class="fertility-item"
              onclick={() => onFilterBySource?.(source.sourceId)}
            >
              <span class="source-id mono">{source.sourceId}</span>
              <div class="fertility-bar">
                <div
                  class="fertility-fill"
                  style="width: {(source.count / stats.sourceFertility[0].count) * 100}%"
                ></div>
              </div>
              <span class="source-count">{source.count} syntheses</span>
            </button>
          {/each}
        </div>
      </div>
    {/if}
  </div>
</div>

<style>
  .insights-panel {
    margin-bottom: var(--space-8);
  }

  .stat-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
    gap: var(--space-3);
    margin-bottom: var(--space-6);
  }

  .stat-card {
    padding: var(--space-4);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    text-align: center;
    transition: all var(--duration-normal) var(--ease-water);
  }

  .stat-card:hover {
    background: var(--surface-2);
    border-color: var(--type-color, var(--border-visible));
  }

  .stat-icon {
    font-size: var(--text-2xl);
    margin-bottom: var(--space-2);
    color: var(--type-color);
    text-shadow: 0 0 8px var(--type-color);
  }

  .stat-value {
    font-size: var(--text-3xl);
    font-weight: 600;
    color: var(--text-primary);
    margin-bottom: var(--space-1);
  }

  .stat-label {
    font-size: var(--text-sm);
    color: var(--text-secondary);
    text-transform: capitalize;
  }

  .stat-sublabel {
    font-size: var(--text-xs);
    color: var(--text-muted);
    margin-top: var(--space-1);
  }

  .insights-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
    gap: var(--space-4);
  }

  .insight-section {
    padding: var(--space-5);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-lg);
    transition: all var(--duration-normal) var(--ease-water);
  }

  .insight-section:hover {
    background: var(--surface-2);
  }

  .insight-section h3 {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    font-size: var(--text-lg);
    font-weight: 600;
    color: var(--text-primary);
    margin-bottom: var(--space-2);
  }

  .section-icon {
    font-size: var(--text-xl);
  }

  .section-description {
    font-size: var(--text-sm);
    color: var(--text-muted);
    margin-bottom: var(--space-4);
  }

  /* Danger Zone Styling */
  .danger-zone {
    border-left: 3px solid var(--danger);
  }

  .danger-zone .section-icon {
    color: var(--danger);
  }

  /* Medicine Cabinet Styling */
  .medicine-cabinet {
    border-left: 3px solid var(--success);
  }

  .medicine-cabinet .section-icon {
    color: var(--success);
  }

  /* Pattern Echoes Styling */
  .pattern-echoes {
    border-left: 3px solid var(--glow-cyan);
  }

  .pattern-echoes .section-icon {
    color: var(--glow-cyan);
  }

  /* Source Fertility Styling */
  .source-fertility {
    border-left: 3px solid var(--glow-purple);
  }

  .source-fertility .section-icon {
    color: var(--glow-purple);
  }

  .insight-list {
    display: flex;
    flex-direction: column;
    gap: var(--space-3);
  }

  .insight-item {
    padding: var(--space-3);
    background: var(--surface-2);
    border-radius: var(--radius-md);
    transition: background var(--duration-fast) var(--ease-water);
  }

  .insight-item:hover {
    background: var(--surface-3);
  }

  .insight-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: var(--space-2);
  }

  .insight-label {
    font-weight: 500;
    color: var(--text-primary);
    font-size: var(--text-sm);
  }

  .concentration-badge {
    padding: var(--space-1) var(--space-2);
    background: var(--danger);
    color: var(--void-0);
    border-radius: var(--radius-sm);
    font-size: var(--text-xs);
    font-weight: 600;
  }

  .concentration-badge.medicine {
    background: var(--success);
  }

  .insight-description {
    font-size: var(--text-xs);
    color: var(--text-secondary);
    line-height: var(--leading-relaxed);
    margin-bottom: var(--space-2);
  }

  .insight-application {
    font-size: var(--text-xs);
    color: var(--text-muted);
    font-style: italic;
  }

  .insight-meta {
    display: flex;
    gap: var(--space-2);
    font-size: var(--text-xs);
    color: var(--text-muted);
  }

  .source-count {
    font-family: var(--font-mono);
  }

  /* Pattern Echoes */
  .echo-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
    gap: var(--space-2);
  }

  .echo-chip {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: var(--space-2) var(--space-3);
    background: var(--surface-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .echo-chip:hover {
    background: var(--surface-3);
    border-color: var(--glow-cyan);
    transform: translateY(-1px);
  }

  .echo-keyword {
    font-size: var(--text-sm);
    color: var(--text-primary);
    text-transform: capitalize;
  }

  .echo-count {
    font-size: var(--text-xs);
    font-weight: 600;
    color: var(--glow-cyan);
    background: var(--surface-3);
    padding: 2px 6px;
    border-radius: var(--radius-sm);
  }

  /* Source Fertility */
  .fertility-list {
    display: flex;
    flex-direction: column;
    gap: var(--space-2);
  }

  .fertility-item {
    display: grid;
    grid-template-columns: auto 1fr auto;
    align-items: center;
    gap: var(--space-3);
    padding: var(--space-2) var(--space-3);
    background: var(--surface-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
    text-align: left;
  }

  .fertility-item:hover {
    background: var(--surface-3);
    border-color: var(--glow-purple);
  }

  .source-id {
    font-size: var(--text-xs);
    color: var(--glow-purple);
  }

  .fertility-bar {
    height: 6px;
    background: var(--surface-3);
    border-radius: var(--radius-full);
    overflow: hidden;
  }

  .fertility-fill {
    height: 100%;
    background: linear-gradient(90deg, var(--glow-purple), var(--glow-cyan));
    border-radius: var(--radius-full);
    transition: width var(--duration-slow) var(--ease-water);
  }
</style>

