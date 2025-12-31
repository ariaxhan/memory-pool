<script lang="ts">
  import { onMount } from 'svelte';
  import type { SynthesisOutput } from '$lib/stores/synthesis';

  let { data }: { data: SynthesisOutput[] } = $props();

  let container: HTMLDivElement;

  async function renderChart() {
    if (!data || data.length === 0) return;

    const Plotly = await import('plotly.js-dist-min');

    // Count by type
    const typeCounts = data.reduce((acc, item) => {
      acc[item.type] = (acc[item.type] || 0) + 1;
      return acc;
    }, {} as Record<string, number>);

    // Group by concentration
    const concentrationData = [1, 2, 3, 4, 5].map(level => ({
      level,
      medicine: data.filter(s => s.concentration === level && s.type === 'medicine').length,
      toxin: data.filter(s => s.concentration === level && s.type === 'toxin').length,
      fuel: data.filter(s => s.concentration === level && s.type === 'fuel').length,
      material: data.filter(s => s.concentration === level && s.type === 'material').length
    }));

    // Type distribution pie
    const typeTrace = {
      labels: Object.keys(typeCounts),
      values: Object.values(typeCounts),
      type: 'pie' as const,
      hole: 0.4,
      marker: {
        colors: ['#41b5a0', '#e65959', '#e6a959', '#5ccfe6', '#9d7cd8']
      },
      textinfo: 'label+value' as const,
      textposition: 'inside' as const,
      domain: { x: [0, 0.45], y: [0, 1] },
      hovertemplate: '%{label}: %{value} (%{percent})<extra></extra>'
    };

    // Concentration stacked bar
    const medicineTrace = {
      x: concentrationData.map(d => d.level),
      y: concentrationData.map(d => d.medicine),
      name: 'Medicine',
      type: 'bar' as const,
      marker: { color: '#41b5a0' },
      xaxis: 'x2',
      yaxis: 'y2'
    };

    const toxinTrace = {
      x: concentrationData.map(d => d.level),
      y: concentrationData.map(d => d.toxin),
      name: 'Toxin',
      type: 'bar' as const,
      marker: { color: '#e65959' },
      xaxis: 'x2',
      yaxis: 'y2'
    };

    const fuelTrace = {
      x: concentrationData.map(d => d.level),
      y: concentrationData.map(d => d.fuel),
      name: 'Fuel',
      type: 'bar' as const,
      marker: { color: '#e6a959' },
      xaxis: 'x2',
      yaxis: 'y2'
    };

    const layout = {
      paper_bgcolor: 'transparent',
      plot_bgcolor: 'transparent',
      font: { family: 'Inter, sans-serif', color: '#a09a8c', size: 11 },
      margin: { t: 40, r: 20, b: 60, l: 60 },
      showlegend: true,
      legend: {
        x: 0.5,
        y: -0.15,
        orientation: 'h' as const,
        xanchor: 'center',
        bgcolor: 'rgba(10, 14, 20, 0.8)',
        bordercolor: 'rgba(255, 255, 255, 0.1)',
        borderwidth: 1
      },
      xaxis: { visible: false, domain: [0, 0.45] },
      yaxis: { visible: false, domain: [0, 1] },
      xaxis2: {
        title: 'Concentration Level',
        domain: [0.55, 1],
        gridcolor: 'rgba(255, 255, 255, 0.05)'
      },
      yaxis2: {
        title: 'Count',
        domain: [0, 1],
        anchor: 'x2',
        gridcolor: 'rgba(255, 255, 255, 0.05)'
      },
      barmode: 'stack' as const,
      annotations: [
        {
          text: 'Type Distribution',
          x: 0.225,
          y: 1.05,
          xref: 'paper',
          yref: 'paper',
          showarrow: false,
          font: { size: 13, color: '#a09a8c' }
        },
        {
          text: 'Concentration Analysis',
          x: 0.775,
          y: 1.05,
          xref: 'paper',
          yref: 'paper',
          showarrow: false,
          font: { size: 13, color: '#a09a8c' }
        }
      ]
    };

    await Plotly.default.newPlot(container, [typeTrace, medicineTrace, toxinTrace, fuelTrace], layout, {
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

<div class="synthesis-analytics" bind:this={container}></div>

<style>
  .synthesis-analytics {
    width: 100%;
    height: 100%;
    min-height: 350px;
  }
</style>
