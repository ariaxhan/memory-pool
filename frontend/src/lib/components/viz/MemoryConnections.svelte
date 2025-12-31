<script lang="ts">
  import { onMount } from 'svelte';
  import type { MemoryMatter } from '$lib/stores/matter';

  let { data }: { data: MemoryMatter[] } = $props();

  let container: HTMLDivElement;

  async function renderChart() {
    if (!data || data.length === 0) return;

    const Plotly = await import('plotly.js-dist-min');

    // Build connection graph from linked_matter
    const connections: Array<{ from: string; to: string }> = [];
    const nodeData: Record<string, { nutrient: number; toxicity: number; connections: number }> = {};

    data.forEach(item => {
      if (!nodeData[item.id]) {
        nodeData[item.id] = {
          nutrient: item.nutrient_density,
          toxicity: item.toxicity,
          connections: 0
        };
      }

      if (item.linked_matter) {
        const links = item.linked_matter.split(',').map(l => l.trim()).filter(Boolean);
        links.forEach(linkedId => {
          connections.push({ from: item.id, to: linkedId });
          nodeData[item.id].connections++;
          if (!nodeData[linkedId]) {
            const linkedItem = data.find(d => d.id === linkedId);
            if (linkedItem) {
              nodeData[linkedId] = {
                nutrient: linkedItem.nutrient_density,
                toxicity: linkedItem.toxicity,
                connections: 1
              };
            }
          } else {
            nodeData[linkedId].connections++;
          }
        });
      }
    });

    // Filter to most connected nodes
    const topNodes = Object.entries(nodeData)
      .sort((a, b) => b[1].connections - a[1].connections)
      .slice(0, 30)
      .map(([id]) => id);

    const filteredConnections = connections.filter(
      c => topNodes.includes(c.from) && topNodes.includes(c.to)
    );

    if (topNodes.length === 0) {
      // No connections - show message
      const trace = {
        x: [0.5],
        y: [0.5],
        text: ['No linked memories found'],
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

    // Create circular layout
    const positions = topNodes.reduce((acc, id, i) => {
      const angle = (2 * Math.PI * i) / topNodes.length;
      acc[id] = {
        x: 0.5 + 0.4 * Math.cos(angle),
        y: 0.5 + 0.4 * Math.sin(angle)
      };
      return acc;
    }, {} as Record<string, { x: number; y: number }>);

    // Create edge trace
    const edgeX: (number | null)[] = [];
    const edgeY: (number | null)[] = [];

    filteredConnections.forEach(({ from, to }) => {
      if (positions[from] && positions[to]) {
        edgeX.push(positions[from].x, positions[to].x, null);
        edgeY.push(positions[from].y, positions[to].y, null);
      }
    });

    // Create node trace
    const nodeTrace = {
      x: topNodes.map(id => positions[id].x),
      y: topNodes.map(id => positions[id].y),
      text: topNodes.map(id => {
        const item = data.find(d => d.id === id);
        return item ? item.raw.substring(0, 30) + '...' : id;
      }),
      mode: 'markers+text' as const,
      type: 'scatter' as const,
      marker: {
        size: topNodes.map(id => 15 + nodeData[id].connections * 3),
        color: topNodes.map(id => {
          const valence = nodeData[id].nutrient - nodeData[id].toxicity;
          if (valence > 1) return '#41b5a0';
          if (valence > 0) return '#5ccfe6';
          if (valence > -1) return '#e6a959';
          return '#e65959';
        }),
        line: { width: 2, color: 'rgba(255, 255, 255, 0.3)' }
      },
      textposition: 'top center' as const,
      textfont: { size: 9, color: '#e4e0d6' },
      hovertemplate: topNodes.map(id => {
        const item = data.find(d => d.id === id);
        const excerpt = item ? item.raw.substring(0, 100) : id;
        return `${id}<br>${excerpt}...<br>Connections: ${nodeData[id].connections}<br>T:${nodeData[id].toxicity} N:${nodeData[id].nutrient}<extra></extra>`;
      })
    };

    const edgeTrace = {
      x: edgeX,
      y: edgeY,
      mode: 'lines' as const,
      type: 'scatter' as const,
      line: { color: 'rgba(157, 124, 216, 0.3)', width: 1 },
      hoverinfo: 'none' as const
    };

    const layout = {
      paper_bgcolor: 'transparent',
      plot_bgcolor: 'transparent',
      font: { family: 'Inter, sans-serif', color: '#a09a8c' },
      margin: { t: 40, r: 40, b: 40, l: 40 },
      xaxis: { visible: false, range: [0, 1] },
      yaxis: { visible: false, range: [0, 1] },
      showlegend: false,
      hovermode: 'closest' as const
    };

    await Plotly.default.newPlot(container, [edgeTrace, nodeTrace], layout, {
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

<div class="memory-connections" bind:this={container}></div>

<style>
  .memory-connections {
    width: 100%;
    height: 100%;
    min-height: 400px;
  }
</style>
