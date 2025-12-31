<script lang="ts">
  import { onMount } from 'svelte';
  import type { MemoryMatter } from '$lib/stores/matter';

  let { data }: { data: MemoryMatter[] } = $props();

  let container: HTMLDivElement;

  async function renderChart() {
    if (!data || data.length === 0) return;

    const Plotly = await import('plotly.js-dist-min');

    const sorted = [...data]
      .filter(d => d.timestamp_actual)
      .sort((a, b) => new Date(a.timestamp_actual).getTime() - new Date(b.timestamp_actual).getTime());

    if (sorted.length === 0) return;

    // Create separate traces for toxicity and nutrient density
    const toxicityTrace = {
      x: sorted.map(d => d.timestamp_actual),
      y: sorted.map(d => d.toxicity),
      name: 'Toxicity',
      type: 'scatter' as const,
      mode: 'lines+markers' as const,
      line: { color: '#e65959', width: 2 },
      marker: { size: 6, color: '#e65959' },
      hovertemplate: '%{x}<br>Toxicity: %{y}<extra></extra>'
    };

    const nutrientTrace = {
      x: sorted.map(d => d.timestamp_actual),
      y: sorted.map(d => d.nutrient_density),
      name: 'Nutrient Density',
      type: 'scatter' as const,
      mode: 'lines+markers' as const,
      line: { color: '#41b5a0', width: 2 },
      marker: { size: 6, color: '#41b5a0' },
      hovertemplate: '%{x}<br>Nutrient: %{y}<extra></extra>'
    };

    // Calculate moving average for emotional balance
    const windowSize = 5;
    const balanceData: { x: string; y: number }[] = [];

    for (let i = windowSize - 1; i < sorted.length; i++) {
      const window = sorted.slice(i - windowSize + 1, i + 1);
      const avgNutrient = window.reduce((sum, d) => sum + d.nutrient_density, 0) / windowSize;
      const avgToxicity = window.reduce((sum, d) => sum + d.toxicity, 0) / windowSize;
      balanceData.push({
        x: sorted[i].timestamp_actual,
        y: avgNutrient - avgToxicity
      });
    }

    const balanceTrace = {
      x: balanceData.map(d => d.x),
      y: balanceData.map(d => d.y),
      name: 'Emotional Balance',
      type: 'scatter' as const,
      mode: 'lines' as const,
      line: { color: '#9d7cd8', width: 3, dash: 'dot' as const },
      yaxis: 'y2',
      hovertemplate: '%{x}<br>Balance: %{y:.1f}<extra></extra>'
    };

    const layout = {
      paper_bgcolor: 'transparent',
      plot_bgcolor: 'transparent',
      font: { family: 'Inter, sans-serif', color: '#a09a8c' },
      margin: { t: 40, r: 60, b: 60, l: 60 },
      xaxis: {
        gridcolor: 'rgba(255, 255, 255, 0.05)',
        title: 'Date'
      },
      yaxis: {
        title: 'Intensity (0-5)',
        gridcolor: 'rgba(255, 255, 255, 0.05)',
        range: [0, 5.5]
      },
      yaxis2: {
        title: 'Balance',
        overlaying: 'y',
        side: 'right' as const,
        gridcolor: 'rgba(157, 124, 216, 0.1)',
        range: [-5, 5]
      },
      legend: {
        x: 0.02,
        y: 0.98,
        bgcolor: 'rgba(10, 14, 20, 0.8)',
        bordercolor: 'rgba(255, 255, 255, 0.1)',
        borderwidth: 1
      },
      hovermode: 'x unified' as const
    };

    await Plotly.default.newPlot(container, [toxicityTrace, nutrientTrace, balanceTrace], layout, {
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

<div class="emotional-trajectory" bind:this={container}></div>

<style>
  .emotional-trajectory {
    width: 100%;
    height: 100%;
    min-height: 350px;
  }
</style>
