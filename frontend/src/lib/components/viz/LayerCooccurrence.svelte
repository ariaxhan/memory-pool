<script lang="ts">
  import { onMount } from 'svelte';
  import type { MemoryMatter } from '$lib/stores/matter';

  let { data, onMemoryClick }: {
    data: MemoryMatter[];
    onMemoryClick?: (id: string) => void;
  } = $props();

  let container: HTMLDivElement;

  async function renderChart() {
    if (!data || data.length === 0) return;

    const Plotly = await import('plotly.js-dist-min');

    const layers = ['work', 'self', 'relational', 'environmental', 'financial'];

    // Build co-occurrence matrix
    const matrix: number[][] = layers.map(() => layers.map(() => 0));

    data.forEach(item => {
      const itemLayers = item.layers.split('|').map(l => l.trim());
      itemLayers.forEach(layer1 => {
        const idx1 = layers.indexOf(layer1);
        if (idx1 === -1) return;

        itemLayers.forEach(layer2 => {
          const idx2 = layers.indexOf(layer2);
          if (idx2 === -1) return;

          matrix[idx1][idx2]++;
        });
      });
    });

    const trace = {
      z: matrix,
      x: layers,
      y: layers,
      type: 'heatmap' as const,
      colorscale: [
        [0, '#0a0e14'],
        [0.2, '#1a2332'],
        [0.4, '#2d3f5f'],
        [0.6, '#41b5a0'],
        [0.8, '#5ccfe6'],
        [1, '#9d7cd8']
      ],
      hovertemplate: '%{y} + %{x}<br>Co-occurrences: %{z}<extra></extra>',
      showscale: true,
      colorbar: {
        title: 'Count',
        titleside: 'right',
        tickmode: 'linear',
        thickness: 15,
        len: 0.7,
        bgcolor: 'rgba(10, 14, 20, 0.8)',
        bordercolor: 'rgba(255, 255, 255, 0.1)',
        borderwidth: 1
      }
    };

    const layout = {
      paper_bgcolor: 'transparent',
      plot_bgcolor: 'transparent',
      font: { family: 'Inter, sans-serif', color: '#a09a8c' },
      margin: { t: 40, r: 100, b: 80, l: 100 },
      xaxis: {
        title: '',
        tickangle: -45,
        side: 'bottom' as const,
        tickfont: { size: 11 }
      },
      yaxis: {
        title: '',
        tickfont: { size: 11 }
      },
      annotations: [] as any[]
    };

    // Add text annotations for values
    for (let i = 0; i < layers.length; i++) {
      for (let j = 0; j < layers.length; j++) {
        const annotation = {
          x: layers[j],
          y: layers[i],
          text: matrix[i][j].toString(),
          showarrow: false,
          font: {
            color: matrix[i][j] > (Math.max(...matrix.flat()) / 2) ? '#0a0e14' : '#e4e0d6',
            size: 12,
            family: 'Inter, sans-serif'
          }
        };
        layout.annotations.push(annotation);
      }
    }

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

<div class="layer-cooccurrence" bind:this={container}></div>

<style>
  .layer-cooccurrence {
    width: 100%;
    max-width: 100%;
    height: 100%;
    min-height: 350px;
    overflow: hidden;
  }
</style>
