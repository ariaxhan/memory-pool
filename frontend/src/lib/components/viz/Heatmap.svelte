<script lang="ts">
  import { onMount } from 'svelte';
  import type { MemoryMatter } from '$lib/stores/matter';

  let { data }: { data: MemoryMatter[] } = $props();

  let container: HTMLDivElement;

  function parseLayers(layerStr: string): string[] {
    return layerStr.split('|').map(l => l.trim().toLowerCase());
  }

  async function renderChart() {
    if (!data || data.length === 0) return;

    const Plotly = await import('plotly.js-dist-min');

    const layers = ['work', 'self', 'relational', 'environmental', 'financial'];
    const timeCounts: Record<string, Record<string, number>> = {};

    data.forEach(item => {
      if (!item.timestamp_actual) return;
      const date = new Date(item.timestamp_actual);
      const month = `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}`;

      if (!timeCounts[month]) {
        timeCounts[month] = {};
        layers.forEach(l => timeCounts[month][l] = 0);
      }

      parseLayers(item.layers).forEach(layer => {
        if (layers.includes(layer)) {
          timeCounts[month][layer]++;
        }
      });
    });

    const months = Object.keys(timeCounts).sort();
    const z = layers.map(layer =>
      months.map(month => timeCounts[month]?.[layer] || 0)
    );

    const trace = {
      z,
      x: months,
      y: layers.map(l => l.charAt(0).toUpperCase() + l.slice(1)),
      type: 'heatmap' as const,
      colorscale: [
        [0, 'rgba(10, 14, 20, 1)'],
        [0.5, 'rgba(92, 207, 230, 0.5)'],
        [1, 'rgba(230, 169, 89, 1)']
      ],
      showscale: true,
      hovertemplate: '%{y}: %{z} entries<br>%{x}<extra></extra>'
    };

    const layout = {
      paper_bgcolor: 'transparent',
      plot_bgcolor: 'transparent',
      font: { family: 'Inter, sans-serif', color: '#a09a8c' },
      margin: { t: 20, r: 80, b: 60, l: 100 },
      xaxis: { tickangle: -45 },
      yaxis: {}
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

<div class="heatmap-chart" bind:this={container}></div>

<style>
  .heatmap-chart {
    width: 100%;
    height: 100%;
    min-height: 250px;
  }
</style>
