<script lang="ts">
  import { onMount } from 'svelte';
  import type { MemoryMatter } from '$lib/stores/matter';

  let { data }: { data: MemoryMatter[] } = $props();

  let container: HTMLDivElement;

  async function renderChart() {
    if (!data || data.length === 0) return;

    const Plotly = await import('plotly.js-dist-min');

    // Group by week
    const weekCounts: Record<string, { count: number; avgToxicity: number; avgNutrient: number }> = {};

    data.forEach(item => {
      if (!item.timestamp_actual) return;

      const date = new Date(item.timestamp_actual);
      const startOfYear = new Date(date.getFullYear(), 0, 1);
      const weekNum = Math.ceil(((date.getTime() - startOfYear.getTime()) / 86400000 + startOfYear.getDay() + 1) / 7);
      const key = `${date.getFullYear()}-W${String(weekNum).padStart(2, '0')}`;

      if (!weekCounts[key]) {
        weekCounts[key] = { count: 0, avgToxicity: 0, avgNutrient: 0 };
      }
      weekCounts[key].count++;
      weekCounts[key].avgToxicity += item.toxicity;
      weekCounts[key].avgNutrient += item.nutrient_density;
    });

    // Convert to array and calculate averages
    const weeks = Object.entries(weekCounts).map(([week, stats]) => ({
      week,
      count: stats.count,
      avgToxicity: stats.avgToxicity / stats.count,
      avgNutrient: stats.avgNutrient / stats.count,
      emotionalIntensity: (stats.avgToxicity + stats.avgNutrient) / 2
    })).sort((a, b) => a.week.localeCompare(b.week));

    if (weeks.length === 0) return;

    // Create traces for different metrics
    const countTrace = {
      x: weeks.map(w => w.week),
      y: weeks.map(w => w.count),
      name: 'Activity',
      type: 'bar' as const,
      marker: {
        color: weeks.map(w => w.count),
        colorscale: [[0, '#0a0e14'], [0.5, '#5ccfe6'], [1, '#41b5a0']],
        showscale: false
      },
      yaxis: 'y',
      hovertemplate: '%{x}<br>Entries: %{y}<extra></extra>'
    };

    const intensityTrace = {
      x: weeks.map(w => w.week),
      y: weeks.map(w => w.emotionalIntensity),
      name: 'Emotional Intensity',
      type: 'scatter' as const,
      mode: 'lines' as const,
      line: { color: '#9d7cd8', width: 2 },
      yaxis: 'y2',
      hovertemplate: '%{x}<br>Intensity: %{y:.1f}<extra></extra>'
    };

    const layout = {
      paper_bgcolor: 'transparent',
      plot_bgcolor: 'transparent',
      font: { family: 'Inter, sans-serif', color: '#a09a8c' },
      margin: { t: 40, r: 60, b: 80, l: 60 },
      xaxis: {
        tickangle: -45,
        gridcolor: 'rgba(255, 255, 255, 0.05)'
      },
      yaxis: {
        title: 'Activity (entries)',
        gridcolor: 'rgba(255, 255, 255, 0.05)'
      },
      yaxis2: {
        title: 'Emotional Intensity',
        overlaying: 'y',
        side: 'right' as const,
        gridcolor: 'rgba(157, 124, 216, 0.1)'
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

    await Plotly.default.newPlot(container, [countTrace, intensityTrace], layout, {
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

<div class="temporal-heatmap" bind:this={container}></div>

<style>
  .temporal-heatmap {
    width: 100%;
    height: 100%;
    min-height: 300px;
  }
</style>
