<script lang="ts">
  import { onMount } from 'svelte';
  import type { MemoryMatter } from '$lib/stores/matter';

  let { data }: { data: MemoryMatter[] } = $props();

  let container: HTMLDivElement;

  function extractPatterns(tags: string): string[] {
    return tags
      .split(',')
      .map(t => t.trim())
      .filter(t => t.startsWith('pattern:'))
      .map(t => t.replace('pattern:', '').replace(/_/g, ' '));
  }

  async function renderChart() {
    if (!data || data.length === 0) return;

    const Plotly = await import('plotly.js-dist-min');

    // Group data by year-month and collect patterns
    const timePatterns: Record<string, Record<string, number>> = {};
    const allPatterns = new Set<string>();

    data.forEach(item => {
      if (!item.timestamp_actual) return;

      const date = new Date(item.timestamp_actual);
      const yearMonth = `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}`;

      if (!timePatterns[yearMonth]) {
        timePatterns[yearMonth] = {};
      }

      const patterns = extractPatterns(item.tags);
      patterns.forEach(pattern => {
        allPatterns.add(pattern);
        timePatterns[yearMonth][pattern] = (timePatterns[yearMonth][pattern] || 0) + 1;
      });
    });

    const months = Object.keys(timePatterns).sort();
    const topPatterns = Array.from(allPatterns)
      .map(pattern => ({
        pattern,
        total: Object.values(timePatterns).reduce((sum, month) => sum + (month[pattern] || 0), 0)
      }))
      .sort((a, b) => b.total - a.total)
      .slice(0, 10)
      .map(p => p.pattern);

    if (topPatterns.length === 0) return;

    const traces = topPatterns.map((pattern, i) => {
      const colors = [
        '#41b5a0', '#5ccfe6', '#e6a959', '#9d7cd8', '#e65959',
        '#6b9bd1', '#b8a6d9', '#d4af37', '#87ceeb', '#ff6b9d'
      ];

      return {
        x: months,
        y: months.map(month => timePatterns[month][pattern] || 0),
        name: pattern,
        type: 'scatter' as const,
        mode: 'lines+markers' as const,
        line: { width: 2, color: colors[i % colors.length] },
        marker: { size: 6 },
        stackgroup: 'one' as const,
        hovertemplate: `${pattern}<br>%{x}<br>Count: %{y}<extra></extra>`
      };
    });

    const layout = {
      paper_bgcolor: 'transparent',
      plot_bgcolor: 'transparent',
      font: { family: 'Inter, sans-serif', color: '#a09a8c' },
      margin: { t: 40, r: 120, b: 60, l: 60 },
      xaxis: {
        title: 'Time',
        gridcolor: 'rgba(255, 255, 255, 0.05)',
        tickangle: -45
      },
      yaxis: {
        title: 'Pattern Frequency',
        gridcolor: 'rgba(255, 255, 255, 0.05)'
      },
      legend: {
        x: 1.02,
        y: 1,
        xanchor: 'left',
        font: { size: 10 },
        bgcolor: 'rgba(10, 14, 20, 0.8)',
        bordercolor: 'rgba(255, 255, 255, 0.1)',
        borderwidth: 1
      },
      hovermode: 'x unified' as const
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

<div class="pattern-timeline" bind:this={container}></div>

<style>
  .pattern-timeline {
    width: 100%;
    height: 100%;
    min-height: 350px;
  }
</style>
