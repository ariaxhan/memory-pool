<script lang="ts">
  import { onMount } from 'svelte';
  import type { MemoryMatter } from '$lib/stores/matter';

  let { data }: { data: MemoryMatter[] } = $props();

  let container: HTMLDivElement;

  function parseTags(tagStr: string): string[] {
    return tagStr.split(',').map(t => t.trim()).filter(Boolean);
  }

  async function renderChart() {
    if (!data || data.length === 0) return;

    const Plotly = await import('plotly.js-dist-min');

    const tagCounts: Record<string, number> = {};

    data.forEach(item => {
      parseTags(item.tags).forEach(tag => {
        tagCounts[tag] = (tagCounts[tag] || 0) + 1;
      });
    });

    const tags = Object.entries(tagCounts)
      .filter(([_, count]) => count >= 2)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 30)
      .map(([tag]) => tag);

    if (tags.length === 0) return;

    // Simple circular layout
    const positions = tags.map((tag, i) => {
      const angle = (2 * Math.PI * i) / tags.length;
      return {
        x: 0.5 + 0.4 * Math.cos(angle),
        y: 0.5 + 0.4 * Math.sin(angle),
        tag,
        count: tagCounts[tag]
      };
    });

    const trace = {
      x: positions.map(p => p.x),
      y: positions.map(p => p.y),
      text: positions.map(p => p.tag),
      mode: 'markers+text' as const,
      type: 'scatter' as const,
      marker: {
        size: positions.map(p => 10 + Math.sqrt(p.count) * 3),
        color: 'rgba(92, 207, 230, 0.8)',
        line: { width: 1, color: 'rgba(255, 255, 255, 0.3)' }
      },
      textposition: 'top center' as const,
      textfont: { size: 10, color: '#e4e0d6' },
      hovertemplate: '%{text}: ' + positions.map(p => p.count).join(',') + '<extra></extra>'
    };

    const layout = {
      paper_bgcolor: 'transparent',
      plot_bgcolor: 'transparent',
      font: { family: 'Inter, sans-serif', color: '#a09a8c' },
      margin: { t: 20, r: 20, b: 20, l: 20 },
      xaxis: { visible: false, range: [0, 1] },
      yaxis: { visible: false, range: [0, 1] },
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

<div class="tag-network-chart" bind:this={container}></div>

<style>
  .tag-network-chart {
    width: 100%;
    height: 100%;
    min-height: 250px;
  }
</style>
