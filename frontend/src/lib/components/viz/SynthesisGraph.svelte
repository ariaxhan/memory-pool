<script lang="ts">
  import { onMount } from 'svelte';
  import type { MemoryMatter } from '$lib/stores/matter';
  import type { SynthesisOutput } from '$lib/stores/synthesis';

  let {
    matter,
    synthesis
  }: {
    matter: MemoryMatter[];
    synthesis: SynthesisOutput[];
  } = $props();

  let container: HTMLDivElement;

  async function renderChart() {
    if (!matter || matter.length === 0) return;

    const Plotly = await import('plotly.js-dist-min');

    if (synthesis.length === 0) {
      // Just show matter nodes
      const trace = {
        x: [0.5],
        y: [0.5],
        text: ['No synthesis yet'],
        mode: 'text' as const,
        type: 'scatter' as const,
        textfont: { size: 14, color: '#6b6560' }
      };

      const layout = {
        paper_bgcolor: 'transparent',
        plot_bgcolor: 'transparent',
        margin: { t: 20, r: 20, b: 20, l: 20 },
        xaxis: { visible: false, range: [0, 1] },
        yaxis: { visible: false, range: [0, 1] },
        showlegend: false
      };

      await Plotly.default.newPlot(container, [trace], layout, {
        displayModeBar: false,
        responsive: true
      });
      return;
    }

    // Build connections
    const connectedMatterIds = new Set<string>();
    synthesis.forEach(s => {
      s.derived_from.split(',').forEach(id => connectedMatterIds.add(id.trim()));
    });

    const connectedMatter = matter.filter(m => connectedMatterIds.has(m.id)).slice(0, 10);

    const matterNodes = connectedMatter.map((m, i) => ({
      x: 0.2,
      y: (i + 1) / (connectedMatter.length + 1),
      label: m.id
    }));

    const synthesisNodes = synthesis.slice(0, 10).map((s, i) => ({
      x: 0.8,
      y: (i + 1) / (synthesis.length + 1),
      label: s.label,
      id: s.id
    }));

    const edgeX: (number | null)[] = [];
    const edgeY: (number | null)[] = [];

    synthesis.slice(0, 10).forEach((s, si) => {
      s.derived_from.split(',').forEach(sourceId => {
        const mi = connectedMatter.findIndex(m => m.id === sourceId.trim());
        if (mi >= 0 && si < synthesisNodes.length) {
          edgeX.push(matterNodes[mi].x, synthesisNodes[si].x, null);
          edgeY.push(matterNodes[mi].y, synthesisNodes[si].y, null);
        }
      });
    });

    const traces = [
      {
        x: edgeX,
        y: edgeY,
        mode: 'lines' as const,
        type: 'scatter' as const,
        line: { color: 'rgba(157, 124, 216, 0.4)', width: 2 },
        hoverinfo: 'none' as const
      },
      {
        x: matterNodes.map(n => n.x),
        y: matterNodes.map(n => n.y),
        text: matterNodes.map(n => n.label),
        mode: 'markers+text' as const,
        type: 'scatter' as const,
        marker: { size: 15, color: 'rgba(92, 207, 230, 0.8)' },
        textposition: 'left' as const
      },
      {
        x: synthesisNodes.map(n => n.x),
        y: synthesisNodes.map(n => n.y),
        text: synthesisNodes.map(n => n.label),
        mode: 'markers+text' as const,
        type: 'scatter' as const,
        marker: { size: 20, color: 'rgba(65, 181, 160, 0.9)', symbol: 'diamond' },
        textposition: 'right' as const
      }
    ];

    const layout = {
      paper_bgcolor: 'transparent',
      plot_bgcolor: 'transparent',
      font: { family: 'Inter, sans-serif', color: '#a09a8c' },
      margin: { t: 20, r: 100, b: 20, l: 60 },
      xaxis: { visible: false, range: [0, 1] },
      yaxis: { visible: false, range: [0, 1] },
      showlegend: false
    };

    await Plotly.default.newPlot(container, traces, layout, {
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

<div class="synthesis-graph-chart" bind:this={container}></div>

<style>
  .synthesis-graph-chart {
    width: 100%;
    height: 100%;
    min-height: 300px;
  }
</style>
