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

    // Categorize entries into quadrants
    const quadrants = {
      productive: data.filter(d => d.toxicity >= 3 && d.nutrient_density >= 3),
      insight: data.filter(d => d.toxicity < 3 && d.nutrient_density >= 3),
      mundane: data.filter(d => d.toxicity < 3 && d.nutrient_density < 3),
      processing: data.filter(d => d.toxicity >= 3 && d.nutrient_density < 3)
    };

    const trace = {
      x: data.map(d => d.toxicity),
      y: data.map(d => d.nutrient_density),
      text: data.map(d => `${d.id}: ${d.raw.substring(0, 60)}...`),
      customdata: data.map(d => d.id),
      mode: 'markers' as const,
      type: 'scatter' as const,
      marker: {
        size: 12,
        color: data.map(d => {
          if (d.toxicity >= 3 && d.nutrient_density >= 3) return '#9d7cd8'; // Productive pain
          if (d.toxicity < 3 && d.nutrient_density >= 3) return '#41b5a0'; // Pure insight
          if (d.toxicity < 3 && d.nutrient_density < 3) return '#6b6560'; // Mundane
          return '#e65959'; // Needs processing
        }),
        opacity: 0.7,
        line: { width: 1, color: 'rgba(255, 255, 255, 0.3)' }
      },
      hovertemplate: '%{text}<br>Toxicity: %{x}<br>Nutrient: %{y}<extra></extra>'
    };

    const layout = {
      paper_bgcolor: 'transparent',
      plot_bgcolor: 'transparent',
      font: { family: 'Inter, sans-serif', color: '#a09a8c' },
      margin: { t: 60, r: 40, b: 80, l: 60 },
      xaxis: {
        title: 'Toxicity (Pain Level)',
        gridcolor: 'rgba(255, 255, 255, 0.05)',
        range: [-0.3, 5.3],
        zeroline: false
      },
      yaxis: {
        title: 'Nutrient Density (Insight Value)',
        gridcolor: 'rgba(255, 255, 255, 0.05)',
        range: [-0.3, 5.3],
        zeroline: false
      },
      shapes: [
        // Vertical divider at x=3
        {
          type: 'line' as const,
          x0: 3, x1: 3,
          y0: -0.3, y1: 5.3,
          line: { color: 'rgba(255, 255, 255, 0.3)', width: 2, dash: 'dash' as const }
        },
        // Horizontal divider at y=3
        {
          type: 'line' as const,
          x0: -0.3, x1: 5.3,
          y0: 3, y1: 3,
          line: { color: 'rgba(255, 255, 255, 0.3)', width: 2, dash: 'dash' as const }
        }
      ],
      annotations: [
        {
          text: `Pure Insight<br>${quadrants.insight.length} entries`,
          x: 1.5, y: 4.8,
          showarrow: false,
          font: { size: 12, color: '#41b5a0', family: 'Inter, sans-serif' },
          bgcolor: 'rgba(10, 14, 20, 0.8)',
          borderpad: 4
        },
        {
          text: `Productive Pain<br>${quadrants.productive.length} entries`,
          x: 4, y: 4.8,
          showarrow: false,
          font: { size: 12, color: '#9d7cd8', family: 'Inter, sans-serif' },
          bgcolor: 'rgba(10, 14, 20, 0.8)',
          borderpad: 4
        },
        {
          text: `Mundane<br>${quadrants.mundane.length} entries`,
          x: 1.5, y: 0.5,
          showarrow: false,
          font: { size: 12, color: '#6b6560', family: 'Inter, sans-serif' },
          bgcolor: 'rgba(10, 14, 20, 0.8)',
          borderpad: 4
        },
        {
          text: `Needs Processing<br>${quadrants.processing.length} entries`,
          x: 4, y: 0.5,
          showarrow: false,
          font: { size: 12, color: '#e65959', family: 'Inter, sans-serif' },
          bgcolor: 'rgba(10, 14, 20, 0.8)',
          borderpad: 4
        }
      ],
      showlegend: false,
      hovermode: 'closest' as const
    };

    await Plotly.default.newPlot(container, [trace], layout, {
      displayModeBar: true,
      displaylogo: false,
      responsive: true
    });

    // Add click handler
    if (onMemoryClick) {
      (container as any).on('plotly_click', (eventData: any) => {
        const pointIndex = eventData.points[0].pointIndex;
        const memoryId = data[pointIndex].id;
        onMemoryClick(memoryId);
      });
    }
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

<div class="emotional-quadrants" bind:this={container}></div>

<style>
  .emotional-quadrants {
    width: 100%;
    height: 100%;
    min-height: 400px;
  }
</style>
