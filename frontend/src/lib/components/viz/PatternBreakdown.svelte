<script lang="ts">
  import { onMount } from 'svelte';
  import type { MemoryMatter } from '$lib/stores/matter';

  let { data }: { data: MemoryMatter[] } = $props();

  let container: HTMLDivElement;

  function parseLayers(layerStr: string): string[] {
    return layerStr.split('|').map(l => l.trim());
  }

  async function renderChart() {
    if (!data || data.length === 0) return;

    const Plotly = await import('plotly.js-dist-min');

    // Count layers
    const layerCounts: Record<string, number> = {};
    data.forEach(item => {
      parseLayers(item.layers).forEach(layer => {
        layerCounts[layer] = (layerCounts[layer] || 0) + 1;
      });
    });

    // Count sources
    const sourceCounts: Record<string, number> = {};
    data.forEach(item => {
      sourceCounts[item.source_type] = (sourceCounts[item.source_type] || 0) + 1;
    });

    // Count decay states
    const decayCounts: Record<string, number> = {};
    data.forEach(item => {
      decayCounts[item.decay_state] = (decayCounts[item.decay_state] || 0) + 1;
    });

    const layerTrace = {
      labels: Object.keys(layerCounts),
      values: Object.values(layerCounts),
      type: 'pie' as const,
      hole: 0.4,
      marker: {
        colors: ['#5ccfe6', '#41b5a0', '#e6a959', '#9d7cd8', '#6b6560']
      },
      textinfo: 'label+percent' as const,
      textposition: 'inside' as const,
      domain: { x: [0, 0.32], y: [0, 1] },
      hovertemplate: '%{label}: %{value}<extra></extra>'
    };

    const sourceTrace = {
      labels: Object.keys(sourceCounts),
      values: Object.values(sourceCounts),
      type: 'pie' as const,
      hole: 0.4,
      marker: {
        colors: ['#5ccfe6', '#41b5a0', '#e6a959', '#9d7cd8']
      },
      textinfo: 'label+percent' as const,
      textposition: 'inside' as const,
      domain: { x: [0.34, 0.66], y: [0, 1] },
      hovertemplate: '%{label}: %{value}<extra></extra>'
    };

    const decayTrace = {
      labels: Object.keys(decayCounts),
      values: Object.values(decayCounts),
      type: 'pie' as const,
      hole: 0.4,
      marker: {
        colors: ['#41b5a0', '#e6a959', '#6b6560']
      },
      textinfo: 'label+percent' as const,
      textposition: 'inside' as const,
      domain: { x: [0.68, 1], y: [0, 1] },
      hovertemplate: '%{label}: %{value}<extra></extra>'
    };

    const layout = {
      paper_bgcolor: 'transparent',
      plot_bgcolor: 'transparent',
      font: { family: 'Inter, sans-serif', color: '#a09a8c', size: 11 },
      margin: { t: 40, r: 20, b: 40, l: 20 },
      showlegend: false,
      annotations: [
        {
          text: 'Layers',
          x: 0.16,
          y: -0.1,
          xref: 'paper',
          yref: 'paper',
          showarrow: false,
          font: { size: 12, color: '#a09a8c' }
        },
        {
          text: 'Sources',
          x: 0.5,
          y: -0.1,
          xref: 'paper',
          yref: 'paper',
          showarrow: false,
          font: { size: 12, color: '#a09a8c' }
        },
        {
          text: 'Decay',
          x: 0.84,
          y: -0.1,
          xref: 'paper',
          yref: 'paper',
          showarrow: false,
          font: { size: 12, color: '#a09a8c' }
        }
      ]
    };

    await Plotly.default.newPlot(container, [layerTrace, sourceTrace, decayTrace], layout, {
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

<div class="pattern-breakdown-chart" bind:this={container}></div>

<style>
  .pattern-breakdown-chart {
    width: 100%;
    height: 100%;
    min-height: 300px;
  }
</style>
