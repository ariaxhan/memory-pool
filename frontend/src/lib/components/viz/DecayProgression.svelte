<script lang="ts">
  import { onMount } from 'svelte';
  import type { MemoryMatter } from '$lib/stores/matter';

  let { data }: { data: MemoryMatter[] } = $props();

  let container: HTMLDivElement;

  async function renderChart() {
    if (!data || data.length === 0) return;

    const Plotly = await import('plotly.js-dist-min');

    // Group by year-month and count decay states
    const timeDecay: Record<string, { fresh: number; composting: number; inert: number }> = {};

    data.forEach(item => {
      if (!item.timestamp_actual) return;

      const date = new Date(item.timestamp_actual);
      const yearMonth = `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}`;

      if (!timeDecay[yearMonth]) {
        timeDecay[yearMonth] = { fresh: 0, composting: 0, inert: 0 };
      }

      if (item.decay_state === 'fresh') timeDecay[yearMonth].fresh++;
      else if (item.decay_state === 'composting') timeDecay[yearMonth].composting++;
      else if (item.decay_state === 'inert') timeDecay[yearMonth].inert++;
    });

    const months = Object.keys(timeDecay).sort();

    const freshTrace = {
      x: months,
      y: months.map(m => timeDecay[m].fresh),
      name: 'Fresh',
      type: 'bar' as const,
      marker: { color: '#41b5a0' },
      hovertemplate: 'Fresh: %{y}<extra></extra>'
    };

    const compostingTrace = {
      x: months,
      y: months.map(m => timeDecay[m].composting),
      name: 'Composting',
      type: 'bar' as const,
      marker: { color: '#e6a959' },
      hovertemplate: 'Composting: %{y}<extra></extra>'
    };

    const inertTrace = {
      x: months,
      y: months.map(m => timeDecay[m].inert),
      name: 'Inert',
      type: 'bar' as const,
      marker: { color: '#6b6560' },
      hovertemplate: 'Inert: %{y}<extra></extra>'
    };

    const layout = {
      paper_bgcolor: 'transparent',
      plot_bgcolor: 'transparent',
      font: { family: 'Inter, sans-serif', color: '#a09a8c' },
      margin: { t: 40, r: 40, b: 80, l: 60 },
      xaxis: {
        title: 'Time',
        gridcolor: 'rgba(255, 255, 255, 0.05)',
        tickangle: -45
      },
      yaxis: {
        title: 'Entry Count',
        gridcolor: 'rgba(255, 255, 255, 0.05)'
      },
      barmode: 'stack' as const,
      legend: {
        x: 0.02,
        y: 0.98,
        bgcolor: 'rgba(10, 14, 20, 0.8)',
        bordercolor: 'rgba(255, 255, 255, 0.1)',
        borderwidth: 1
      },
      hovermode: 'x unified' as const
    };

    await Plotly.default.newPlot(container, [freshTrace, compostingTrace, inertTrace], layout, {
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

<div class="decay-progression" bind:this={container}></div>

<style>
  .decay-progression {
    width: 100%;
    height: 100%;
    min-height: 300px;
  }
</style>
