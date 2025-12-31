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
      .map(t => t.replace('pattern:', ''));
  }

  async function renderChart() {
    if (!data || data.length === 0) return;

    const Plotly = await import('plotly.js-dist-min');

    // Count patterns and co-occurrences
    const patternCounts: Record<string, number> = {};
    const cooccurrences: Record<string, Record<string, number>> = {};

    data.forEach(item => {
      const patterns = extractPatterns(item.tags);
      patterns.forEach(pattern => {
        patternCounts[pattern] = (patternCounts[pattern] || 0) + 1;

        // Track co-occurrences
        patterns.forEach(otherPattern => {
          if (pattern !== otherPattern) {
            if (!cooccurrences[pattern]) cooccurrences[pattern] = {};
            cooccurrences[pattern][otherPattern] = (cooccurrences[pattern][otherPattern] || 0) + 1;
          }
        });
      });
    });

    const patterns = Object.entries(patternCounts)
      .filter(([_, count]) => count >= 2)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 15)
      .map(([pattern]) => pattern);

    if (patterns.length === 0) return;

    // Layout patterns in a circle
    const positions = patterns.map((pattern, i) => {
      const angle = (2 * Math.PI * i) / patterns.length;
      return {
        x: Math.cos(angle),
        y: Math.sin(angle),
        pattern,
        count: patternCounts[pattern]
      };
    });

    // Create edges for co-occurrences
    const edgeX: (number | null)[] = [];
    const edgeY: (number | null)[] = [];
    const edgeWeights: number[] = [];

    positions.forEach((pos1, i) => {
      positions.forEach((pos2, j) => {
        if (i < j) {
          const weight = cooccurrences[pos1.pattern]?.[pos2.pattern] || 0;
          if (weight > 0) {
            edgeX.push(pos1.x, pos2.x, null);
            edgeY.push(pos1.y, pos2.y, null);
            edgeWeights.push(weight);
          }
        }
      });
    });

    const traces = [
      // Edges
      {
        x: edgeX,
        y: edgeY,
        mode: 'lines' as const,
        type: 'scatter' as const,
        line: { color: 'rgba(157, 124, 216, 0.3)', width: 1 },
        hoverinfo: 'none' as const
      },
      // Nodes
      {
        x: positions.map(p => p.x),
        y: positions.map(p => p.y),
        text: positions.map(p => p.pattern.replace(/_/g, ' ')),
        mode: 'markers+text' as const,
        type: 'scatter' as const,
        marker: {
          size: positions.map(p => 15 + Math.sqrt(p.count) * 5),
          color: positions.map(p => {
            // Color by pattern type
            if (p.pattern.includes('rescue')) return '#41b5a0';
            if (p.pattern.includes('violence')) return '#e65959';
            if (p.pattern.includes('ephemeral')) return '#9d7cd8';
            if (p.pattern.includes('attention')) return '#e6a959';
            return '#5ccfe6';
          }),
          line: { width: 2, color: 'rgba(255, 255, 255, 0.3)' }
        },
        textposition: 'top center' as const,
        textfont: { size: 10, color: '#e4e0d6' },
        hovertemplate: positions.map(p => `${p.pattern}<br>Count: ${p.count}<extra></extra>`)
      }
    ];

    const layout = {
      paper_bgcolor: 'transparent',
      plot_bgcolor: 'transparent',
      font: { family: 'Inter, sans-serif', color: '#a09a8c' },
      margin: { t: 40, r: 40, b: 40, l: 40 },
      xaxis: { visible: false, range: [-1.5, 1.5] },
      yaxis: { visible: false, range: [-1.5, 1.5] },
      showlegend: false,
      hovermode: 'closest' as const
    };

    await Plotly.default.newPlot(container, traces, layout, {
      displayModeBar: false,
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

<div class="pattern-network" bind:this={container}></div>

<style>
  .pattern-network {
    width: 100%;
    height: 100%;
    min-height: 400px;
  }
</style>
