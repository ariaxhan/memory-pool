<script lang="ts">
  import { onMount } from 'svelte';
  import type { MemoryMatter } from '$lib/stores/matter';

  let { data }: { data: MemoryMatter[] } = $props();

  let container: HTMLDivElement;

  async function renderChart() {
    if (!data || data.length === 0) return;

    const Plotly = await import('plotly.js-dist-min');

    const dates = data
      .map(d => d.timestamp_actual)
      .filter(Boolean);

    const trace = {
      x: dates,
      type: 'histogram' as const,
      marker: {
        color: 'rgba(92, 207, 230, 0.7)',
        line: { color: 'rgba(92, 207, 230, 1)', width: 1 }
      },
      xbins: { size: 7 * 24 * 60 * 60 * 1000 }, // Weekly bins
      hovertemplate: '%{y} entries<br>%{x}<extra></extra>'
    };

    const layout = {
      paper_bgcolor: 'transparent',
      plot_bgcolor: 'transparent',
      font: { family: 'Inter, sans-serif', color: '#a09a8c' },
      margin: { t: 20, r: 20, b: 40, l: 40 },
      xaxis: { gridcolor: 'rgba(255, 255, 255, 0.05)' },
      yaxis: {
        title: 'Entries',
        gridcolor: 'rgba(255, 255, 255, 0.05)'
      },
      bargap: 0.1,
      showlegend: false
    };

    await Plotly.default.newPlot(container, [trace], layout, {
      displayModeBar: true,
      displaylogo: false,
      responsive: true
    });
  }

  onMount(() => {
    renderChart();

    const resizeObserver = new ResizeObserver(async () => {
      const Plotly = await import('plotly.js-dist-min');
      Plotly.default.Plots.resize(container);
    });

    resizeObserver.observe(container);

    return () => resizeObserver.disconnect();
  });
</script>

<div class="timeline-chart" bind:this={container}></div>

<style>
  .timeline-chart {
    width: 100%;
    height: 100%;
    min-height: 250px;
  }
</style>
