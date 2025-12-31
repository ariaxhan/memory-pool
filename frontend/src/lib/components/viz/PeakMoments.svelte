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

    // Calculate significance score (high toxicity + high nutrient = peak moments)
    const enrichedData = data.map(item => ({
      ...item,
      significance: item.toxicity + item.nutrient_density,
      intensity: Math.abs(item.nutrient_density - item.toxicity)
    }));

    // Filter to most significant moments
    const peakMoments = enrichedData
      .filter(d => d.significance >= 6) // At least combined score of 6
      .sort((a, b) => b.significance - a.significance)
      .slice(0, 50);

    if (peakMoments.length === 0) {
      // Show message if no peak moments
      const trace = {
        x: [0.5],
        y: [0.5],
        text: ['No peak moments found (need combined T+N ≥ 6)'],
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

    // Convert dates to timestamps for x-axis
    const timestamps = peakMoments.map(d => new Date(d.timestamp_actual).getTime());

    const trace = {
      x: timestamps,
      y: peakMoments.map(d => d.significance),
      mode: 'markers' as const,
      type: 'scatter' as const,
      marker: {
        size: peakMoments.map(d => 8 + d.intensity * 3),
        color: peakMoments.map(d => {
          const valence = d.nutrient_density - d.toxicity;
          if (valence > 1) return '#41b5a0'; // Productive insight
          if (valence > -1) return '#9d7cd8'; // Balanced intensity
          return '#e65959'; // Processing needed
        }),
        opacity: 0.7,
        line: { width: 1, color: 'rgba(255, 255, 255, 0.3)' }
      },
      text: peakMoments.map(d => d.id),
      customdata: peakMoments.map(d => ({
        id: d.id,
        raw: d.raw,
        toxicity: d.toxicity,
        nutrient: d.nutrient_density
      })),
      hovertemplate:
        '<b>%{customdata.id}</b><br>' +
        '%{customdata.raw}<br>' +
        'Significance: %{y:.1f}<br>' +
        'T:%{customdata.toxicity} N:%{customdata.nutrient}' +
        '<extra></extra>'
    };

    const layout = {
      paper_bgcolor: 'transparent',
      plot_bgcolor: 'transparent',
      font: { family: 'Inter, sans-serif', color: '#a09a8c' },
      margin: { t: 40, r: 40, b: 80, l: 60 },
      xaxis: {
        title: 'Time',
        type: 'date' as const,
        gridcolor: 'rgba(255, 255, 255, 0.05)'
      },
      yaxis: {
        title: 'Significance (Toxicity + Nutrient)',
        gridcolor: 'rgba(255, 255, 255, 0.05)',
        range: [5, 11]
      },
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
        const memoryId = peakMoments[pointIndex].id;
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

<div class="peak-moments" bind:this={container}></div>

<style>
  .peak-moments {
    width: 100%;
    max-width: 100%;
    height: 100%;
    min-height: 400px;
    overflow: hidden;
  }
</style>
