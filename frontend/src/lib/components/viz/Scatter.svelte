<script lang="ts">
  import { onMount } from 'svelte';
  import type { MemoryMatter } from '$lib/stores/matter';

  let { data }: { data: MemoryMatter[] } = $props();

  let container: HTMLDivElement;
  let showQuadrants = true;

  async function renderChart() {
    if (!data || data.length === 0) return;

    const Plotly = await import('plotly.js-dist-min');

    const trace = {
      x: data.map(d => d.toxicity + (Math.random() - 0.5) * 0.2),
      y: data.map(d => d.nutrient_density + (Math.random() - 0.5) * 0.2),
      text: data.map(d => d.raw.substring(0, 50) + '...'),
      mode: 'markers' as const,
      type: 'scatter' as const,
      marker: {
        size: 10,
        color: data.map(d => {
          if (d.decay_state === 'fresh') return 'rgba(65, 181, 160, 0.7)';
          if (d.decay_state === 'composting') return 'rgba(230, 169, 89, 0.7)';
          return 'rgba(107, 101, 96, 0.7)';
        }),
        line: { width: 1, color: 'rgba(255, 255, 255, 0.2)' }
      },
      hovertemplate: '%{text}<br>Toxicity: %{x:.1f}<br>Nutrient: %{y:.1f}<extra></extra>'
    };

    const shapes = showQuadrants ? [
      { type: 'line' as const, x0: 2.5, x1: 2.5, y0: 0, y1: 5, line: { color: 'rgba(255, 255, 255, 0.1)', width: 1, dash: 'dot' as const } },
      { type: 'line' as const, x0: 0, x1: 5, y0: 2.5, y1: 2.5, line: { color: 'rgba(255, 255, 255, 0.1)', width: 1, dash: 'dot' as const } }
    ] : [];

    const layout = {
      paper_bgcolor: 'transparent',
      plot_bgcolor: 'transparent',
      font: { family: 'Inter, sans-serif', color: '#a09a8c' },
      margin: { t: 20, r: 20, b: 50, l: 50 },
      xaxis: {
        title: 'Toxicity',
        gridcolor: 'rgba(255, 255, 255, 0.05)',
        range: [-0.2, 5.2]
      },
      yaxis: {
        title: 'Nutrient Density',
        gridcolor: 'rgba(255, 255, 255, 0.05)',
        range: [-0.2, 5.2]
      },
      shapes,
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

<div class="scatter-chart" bind:this={container}></div>

<style>
  .scatter-chart {
    width: 100%;
    height: 100%;
    min-height: 250px;
  }
</style>
