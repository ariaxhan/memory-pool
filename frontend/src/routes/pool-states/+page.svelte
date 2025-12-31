<script lang="ts">
  import { onMount } from 'svelte';
  import { api } from '$lib/api/client';
  import { plotlyTheme } from '$lib/utils/plotlyTheme';

  // Import Plotly dynamically to avoid SSR issues
  let Plotly: any = $state();

  interface PoolStateRecord {
    snapshot_date: string;
    health: 'thriving' | 'stressed' | 'traumatized' | 'dissociated';
    matter_count: number;
    active_synthesis: string;
    distress_signals: string;
    contamination: string;
  }

  let poolHistory = $state<PoolStateRecord[]>([]);
  let loading = $state(false);
  let observing = $state(false);
  let error = $state('');
  let successMessage = $state('');

  const healthColors = {
    thriving: '#00ffc8',
    stressed: '#ffd700',
    traumatized: '#ff6b6b',
    dissociated: '#666666'
  };

  const healthOrder = {
    thriving: 4,
    stressed: 3,
    traumatized: 2,
    dissociated: 1
  };

  async function loadPoolHistory() {
    loading = true;
    error = '';
    try {
      poolHistory = await api.getPoolHistory(100);
    } catch (err: any) {
      error = err.message || 'Failed to load pool history';
    } finally {
      loading = false;
    }
  }

  async function triggerObservation() {
    observing = true;
    error = '';
    successMessage = '';
    try {
      await api.get('/pool/state');
      successMessage = '✓ Pool state snapshot created successfully';
      
      // Reload history after a brief delay
      setTimeout(() => {
        loadPoolHistory();
        successMessage = '';
      }, 1500);
    } catch (err: any) {
      error = err.message || 'Failed to create pool state snapshot';
    } finally {
      observing = false;
    }
  }

  function renderCharts() {
    if (poolHistory.length === 0) return;

    // Sort by date ascending for time series
    const sorted = [...poolHistory].sort((a, b) => 
      new Date(a.snapshot_date).getTime() - new Date(b.snapshot_date).getTime()
    );

    renderHealthTimeline(sorted);
    renderMatterCountChart(sorted);
    renderHealthDistribution(poolHistory);
    renderDistressSignalsChart(sorted);
  }

  function renderHealthTimeline(sorted: PoolStateRecord[]) {
    const dates = sorted.map(s => s.snapshot_date);
    const healthValues = sorted.map(s => healthOrder[s.health]);
    const healthLabels = sorted.map(s => s.health);
    const colors = sorted.map(s => healthColors[s.health]);

    const trace = {
      x: dates,
      y: healthValues,
      text: healthLabels.map((h, i) => `${h}<br>Count: ${sorted[i].matter_count}`),
      mode: 'lines+markers',
      type: 'scatter',
      marker: {
        size: 10,
        color: colors,
        line: { color: '#0a0f1a', width: 2 }
      },
      line: {
        color: '#00ffc8',
        width: 2,
        shape: 'spline'
      },
      hovertemplate: '<b>%{text}</b><br>Date: %{x}<extra></extra>'
    };

    const layout = {
      ...plotlyTheme,
      title: 'Pool Health Over Time',
      xaxis: { 
        title: 'Date',
        gridcolor: '#1a2332',
        showgrid: true
      },
      yaxis: { 
        title: 'Health Status',
        tickvals: [1, 2, 3, 4],
        ticktext: ['dissociated', 'traumatized', 'stressed', 'thriving'],
        gridcolor: '#1a2332',
        showgrid: true,
        range: [0.5, 4.5]
      },
      height: 400
    };

    Plotly.newPlot('health-timeline', [trace], layout, { responsive: true });
  }

  function renderMatterCountChart(sorted: PoolStateRecord[]) {
    const dates = sorted.map(s => s.snapshot_date);
    const counts = sorted.map(s => s.matter_count);

    const trace = {
      x: dates,
      y: counts,
      type: 'scatter',
      mode: 'lines+markers',
      fill: 'tozeroy',
      fillcolor: 'rgba(0, 255, 200, 0.1)',
      marker: {
        size: 8,
        color: '#00ffc8',
        line: { color: '#0a0f1a', width: 2 }
      },
      line: {
        color: '#00ffc8',
        width: 3,
        shape: 'spline'
      },
      hovertemplate: '<b>%{y} memories</b><br>%{x}<extra></extra>'
    };

    const layout = {
      ...plotlyTheme,
      title: 'Memory Matter Count Over Time',
      xaxis: { 
        title: 'Date',
        gridcolor: '#1a2332',
        showgrid: true
      },
      yaxis: { 
        title: 'Matter Count',
        gridcolor: '#1a2332',
        showgrid: true
      },
      height: 350
    };

    Plotly.newPlot('matter-count-chart', [trace], layout, { responsive: true });
  }

  function renderHealthDistribution(history: PoolStateRecord[]) {
    const healthCounts: Record<string, number> = {
      thriving: 0,
      stressed: 0,
      traumatized: 0,
      dissociated: 0
    };

    history.forEach(s => {
      healthCounts[s.health]++;
    });

    const trace = {
      labels: Object.keys(healthCounts),
      values: Object.values(healthCounts),
      type: 'pie',
      marker: {
        colors: Object.keys(healthCounts).map(k => healthColors[k as keyof typeof healthColors]),
        line: { color: '#0a0f1a', width: 2 }
      },
      textinfo: 'label+percent',
      textfont: { size: 14, color: '#ffffff' },
      hovertemplate: '<b>%{label}</b><br>%{value} snapshots<br>%{percent}<extra></extra>'
    };

    const layout = {
      ...plotlyTheme,
      title: 'Health Status Distribution',
      height: 350,
      showlegend: false
    };

    Plotly.newPlot('health-distribution', [trace], layout, { responsive: true });
  }

  function renderDistressSignalsChart(sorted: PoolStateRecord[]) {
    // Count different types of distress signals
    const dates = sorted.map(s => s.snapshot_date);
    const hasTimelineGaps = sorted.map(s => 
      s.distress_signals.toLowerCase().includes('timeline gaps') ? 1 : 0
    );
    const hasLayerImbalance = sorted.map(s => 
      s.distress_signals.toLowerCase().includes('layer imbalance') ? 1 : 0
    );
    const hasHighToxicity = sorted.map(s => 
      s.distress_signals.toLowerCase().includes('high toxicity') ? 1 : 0
    );

    const traces = [
      {
        x: dates,
        y: hasTimelineGaps,
        name: 'Timeline Gaps',
        type: 'scatter',
        mode: 'lines+markers',
        marker: { color: '#ff6b6b', size: 8 },
        line: { color: '#ff6b6b', width: 2 }
      },
      {
        x: dates,
        y: hasLayerImbalance,
        name: 'Layer Imbalance',
        type: 'scatter',
        mode: 'lines+markers',
        marker: { color: '#ffd700', size: 8 },
        line: { color: '#ffd700', width: 2 }
      },
      {
        x: dates,
        y: hasHighToxicity,
        name: 'High Toxicity',
        type: 'scatter',
        mode: 'lines+markers',
        marker: { color: '#ff1744', size: 8 },
        line: { color: '#ff1744', width: 2 }
      }
    ];

    const layout = {
      ...plotlyTheme,
      title: 'Distress Signals Over Time',
      xaxis: { 
        title: 'Date',
        gridcolor: '#1a2332',
        showgrid: true
      },
      yaxis: { 
        title: 'Signal Present',
        tickvals: [0, 1],
        ticktext: ['No', 'Yes'],
        gridcolor: '#1a2332',
        showgrid: true
      },
      height: 350,
      hovermode: 'x unified'
    };

    Plotly.newPlot('distress-signals-chart', [traces[0], traces[1], traces[2]], layout, { responsive: true });
  }

  // Load Plotly and initial data on mount
  onMount(async () => {
    console.log('[PoolStates] Starting onMount...');

    // Load data first (faster)
    console.log('[PoolStates] Loading pool history...');
    await loadPoolHistory();
    console.log('[PoolStates] Pool history loaded:', poolHistory.length, 'records');

    // Import Plotly only on client side (this is slow)
    console.log('[PoolStates] Loading Plotly...');
    const plotlyModule = await import('plotly.js-dist-min');
    Plotly = plotlyModule.default;
    console.log('[PoolStates] Plotly loaded');
  });

  // Render charts when poolHistory changes and Plotly is loaded
  $effect(() => {
    if (Plotly && poolHistory.length > 0) {
      // Use setTimeout to ensure DOM is ready
      setTimeout(() => {
        renderCharts();
      }, 0);
    }
  });
</script>

<div class="pool-states-page animate-fade-in">
  <header class="page-header">
    <div>
      <h1>Pool State History</h1>
      <p class="muted">Track pool health and evolution over time</p>
    </div>
    <div class="header-actions">
      <button
        class="btn btn-primary"
        onclick={triggerObservation}
        disabled={observing}
      >
        {observing ? 'Observing...' : 'Create Snapshot'}
      </button>
      <button
        class="btn btn-secondary"
        onclick={loadPoolHistory}
        disabled={loading}
      >
        {loading ? 'Loading...' : 'Refresh'}
      </button>
    </div>
  </header>

  {#if successMessage}
    <div class="alert alert-success">
      {successMessage}
    </div>
  {/if}

  {#if error}
    <div class="alert alert-error">
      {error}
    </div>
  {/if}

  {#if loading}
    <div class="loading-state">
      <div class="spinner"></div>
      <p>Loading pool state history...</p>
    </div>
  {:else if poolHistory.length === 0}
    <div class="empty-state surface p-8">
      <div class="empty-icon">📊</div>
      <h3>No Pool States Yet</h3>
      <p>Create your first pool state snapshot to start tracking health over time.</p>
      <button class="btn btn-primary" onclick={triggerObservation}>
        Create First Snapshot
      </button>
    </div>
  {:else}
    <div class="info-box surface p-4 mb-6">
      <h3>📖 What are Pool States?</h3>
      <p>
        Pool states are snapshots of your memory pool's health at specific points in time. 
        Each snapshot analyzes your memories to determine:
      </p>
      <ul>
        <li><strong>Health Status:</strong> Overall pool condition (thriving/stressed/traumatized/dissociated)</li>
        <li><strong>Matter Count:</strong> Total number of memories in the pool</li>
        <li><strong>Active Synthesis:</strong> What the pool is currently processing</li>
        <li><strong>Distress Signals:</strong> Issues like timeline gaps, layer imbalances, or high toxicity</li>
        <li><strong>Contamination:</strong> Quality concerns affecting pool health</li>
      </ul>
      <p class="muted mt-4">
        💡 <strong>Tip:</strong> Create snapshots regularly to track how your pool evolves as you add memories. 
        More temporal diversity enables better ML predictions.
      </p>
    </div>

    <div class="stats-summary surface p-6 mb-6">
      <div class="stat-card">
        <div class="stat-value">{poolHistory.length}</div>
        <div class="stat-label">Total Snapshots</div>
      </div>
      <div class="stat-card">
        <div class="stat-value">{poolHistory[0]?.matter_count || 0}</div>
        <div class="stat-label">Current Matter Count</div>
      </div>
      <div class="stat-card">
        <div class="stat-value health-badge health-{poolHistory[0]?.health || 'dissociated'}">
          {poolHistory[0]?.health || 'unknown'}
        </div>
        <div class="stat-label">Current Health</div>
      </div>
    </div>

    <div class="charts-grid">
      <div class="chart-container surface p-6">
        <div id="health-timeline"></div>
      </div>

      <div class="chart-container surface p-6">
        <div id="matter-count-chart"></div>
      </div>

      <div class="chart-container surface p-6">
        <div id="health-distribution"></div>
      </div>

      <div class="chart-container surface p-6">
        <div id="distress-signals-chart"></div>
      </div>
    </div>

    <div class="history-table surface p-6 mt-6">
      <h3 class="section-title">Recent Snapshots</h3>
      <div class="table-wrapper">
        <table>
          <thead>
            <tr>
              <th>Date</th>
              <th>Health</th>
              <th>Matter Count</th>
              <th>Active Synthesis</th>
              <th>Distress Signals</th>
            </tr>
          </thead>
          <tbody>
            {#each poolHistory.slice(0, 20) as state, i (state.snapshot_date + '-' + i)}
              <tr>
                <td class="date-cell">{new Date(state.snapshot_date).toLocaleDateString()}</td>
                <td>
                  <span class="health-badge health-{state.health}">
                    {state.health}
                  </span>
                </td>
                <td class="number-cell">{state.matter_count}</td>
                <td class="synthesis-cell">{state.active_synthesis}</td>
                <td class="distress-cell">
                  {#if state.distress_signals === 'None detected'}
                    <span class="muted">None detected</span>
                  {:else}
                    <details>
                      <summary>View signals</summary>
                      <div class="distress-details">{state.distress_signals}</div>
                    </details>
                  {/if}
                </td>
              </tr>
            {/each}
          </tbody>
        </table>
      </div>
    </div>
  {/if}
</div>

<style>
  .pool-states-page {
    max-width: 1400px;
    margin: 0 auto;
  }

  .page-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: var(--space-6);
    flex-wrap: wrap;
    gap: var(--space-4);
  }

  .header-actions {
    display: flex;
    gap: var(--space-3);
  }

  .btn {
    padding: var(--space-2) var(--space-4);
    border-radius: var(--radius-md);
    font-size: var(--text-sm);
    font-weight: 500;
    cursor: pointer;
    transition: all var(--duration-normal) var(--ease-water);
    border: none;
  }

  .btn-primary {
    background: var(--glow-cyan);
    color: var(--void-0);
  }

  .btn-primary:hover:not(:disabled) {
    background: var(--glow-cyan-bright);
    box-shadow: 0 0 20px rgba(0, 255, 200, 0.3);
  }

  .btn-secondary {
    background: var(--surface-2);
    color: var(--text-primary);
    border: 1px solid var(--border-color);
  }

  .btn-secondary:hover:not(:disabled) {
    background: var(--surface-3);
  }

  .btn:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  .alert {
    padding: var(--space-4);
    border-radius: var(--radius-md);
    margin-bottom: var(--space-4);
  }

  .alert-success {
    background: rgba(0, 255, 200, 0.1);
    border: 1px solid var(--glow-cyan);
    color: var(--glow-cyan);
  }

  .alert-error {
    background: rgba(255, 107, 107, 0.1);
    border: 1px solid #ff6b6b;
    color: #ff6b6b;
  }

  .loading-state {
    text-align: center;
    padding: var(--space-12);
  }

  .spinner {
    width: 40px;
    height: 40px;
    border: 3px solid var(--surface-3);
    border-top-color: var(--glow-cyan);
    border-radius: 50%;
    animation: spin 1s linear infinite;
    margin: 0 auto var(--space-4);
  }

  @keyframes spin {
    to { transform: rotate(360deg); }
  }

  .empty-state {
    text-align: center;
    padding: var(--space-12);
  }

  .empty-icon {
    font-size: 4rem;
    margin-bottom: var(--space-4);
  }

  .info-box {
    background: var(--surface-1);
    border-left: 3px solid var(--glow-cyan);
  }

  .info-box h3 {
    margin-bottom: var(--space-3);
    color: var(--glow-cyan);
  }

  .info-box ul {
    margin: var(--space-3) 0;
    padding-left: var(--space-6);
  }

  .info-box li {
    margin: var(--space-2) 0;
  }

  .stats-summary {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: var(--space-6);
  }

  .stat-card {
    text-align: center;
  }

  .stat-value {
    font-size: var(--text-3xl);
    font-weight: 600;
    color: var(--glow-cyan);
    margin-bottom: var(--space-2);
  }

  .stat-label {
    font-size: var(--text-sm);
    color: var(--text-secondary);
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
  }

  .charts-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
    gap: var(--space-6);
    margin-bottom: var(--space-6);
  }

  .chart-container {
    min-height: 400px;
  }

  .history-table {
    overflow-x: auto;
  }

  .section-title {
    font-size: var(--text-lg);
    font-weight: 600;
    margin-bottom: var(--space-4);
  }

  .table-wrapper {
    overflow-x: auto;
  }

  table {
    width: 100%;
    border-collapse: collapse;
  }

  th {
    text-align: left;
    padding: var(--space-3);
    font-size: var(--text-sm);
    font-weight: 500;
    color: var(--text-secondary);
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
    border-bottom: 2px solid var(--border-color);
  }

  td {
    padding: var(--space-3);
    border-bottom: 1px solid var(--border-color);
  }

  tr:hover {
    background: var(--surface-2);
  }

  .date-cell {
    white-space: nowrap;
    font-weight: 500;
  }

  .number-cell {
    text-align: right;
    font-variant-numeric: tabular-nums;
  }

  .synthesis-cell {
    max-width: 300px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .distress-cell details {
    cursor: pointer;
  }

  .distress-cell summary {
    color: var(--glow-yellow);
    font-size: var(--text-sm);
  }

  .distress-details {
    margin-top: var(--space-2);
    padding: var(--space-3);
    background: var(--surface-2);
    border-radius: var(--radius-sm);
    font-size: var(--text-sm);
    white-space: pre-wrap;
  }

  .health-badge {
    display: inline-block;
    padding: var(--space-1) var(--space-3);
    border-radius: var(--radius-full);
    font-size: var(--text-xs);
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
  }

  .health-thriving {
    background: rgba(0, 255, 200, 0.2);
    color: var(--glow-cyan);
    border: 1px solid var(--glow-cyan);
  }

  .health-stressed {
    background: rgba(255, 215, 0, 0.2);
    color: var(--glow-yellow);
    border: 1px solid var(--glow-yellow);
  }

  .health-traumatized {
    background: rgba(255, 107, 107, 0.2);
    color: #ff6b6b;
    border: 1px solid #ff6b6b;
  }

  .health-dissociated {
    background: rgba(102, 102, 102, 0.2);
    color: #999;
    border: 1px solid #666;
  }

  @media (max-width: 900px) {
    .charts-grid {
      grid-template-columns: 1fr;
    }

    .page-header {
      flex-direction: column;
    }

    .header-actions {
      width: 100%;
      justify-content: stretch;
    }

    .header-actions button {
      flex: 1;
    }
  }
</style>

