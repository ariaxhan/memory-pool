<script lang="ts">
  import { onMount } from 'svelte';
  import type { MemoryMatter } from '$lib/stores/matter';

  let { data }: { data: MemoryMatter[] } = $props();

  let container: HTMLDivElement;

  const STOP_WORDS = new Set([
    'the', 'be', 'to', 'of', 'and', 'a', 'in', 'that', 'have', 'i', 'it', 'for', 'not', 'on', 'with',
    'he', 'as', 'you', 'do', 'at', 'this', 'but', 'his', 'by', 'from', 'they', 'we', 'say', 'her',
    'she', 'or', 'an', 'will', 'my', 'one', 'all', 'would', 'there', 'their', 'what', 'so', 'up',
    'out', 'if', 'about', 'who', 'get', 'which', 'go', 'me', 'when', 'make', 'can', 'like', 'time',
    'no', 'just', 'him', 'know', 'take', 'people', 'into', 'year', 'your', 'good', 'some', 'could',
    'them', 'see', 'other', 'than', 'then', 'now', 'look', 'only', 'come', 'its', 'over', 'think',
    'also', 'back', 'after', 'use', 'two', 'how', 'our', 'work', 'first', 'well', 'way', 'even',
    'new', 'want', 'because', 'any', 'these', 'give', 'day', 'most', 'us', 'is', 'was', 'am', 'are',
    'been', 'being', 'had', 'has', 'did', 'does', 'having', 'were'
  ]);

  function extractWords(text: string): string[] {
    return text
      .toLowerCase()
      .replace(/[^a-z\s]/g, ' ')
      .split(/\s+/)
      .filter(word => word.length > 3 && !STOP_WORDS.has(word));
  }

  async function renderChart() {
    if (!data || data.length === 0) return;

    const Plotly = await import('plotly.js-dist-min');

    const wordCounts: Record<string, number> = {};

    data.forEach(item => {
      const words = extractWords(item.raw);
      words.forEach(word => {
        wordCounts[word] = (wordCounts[word] || 0) + 1;
      });
    });

    const sortedWords = Object.entries(wordCounts)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 30);

    if (sortedWords.length === 0) return;

    const trace = {
      x: sortedWords.map(([word]) => word),
      y: sortedWords.map(([_, count]) => count),
      type: 'bar' as const,
      marker: {
        color: sortedWords.map((_, i) => {
          const intensity = 1 - (i / sortedWords.length) * 0.6;
          return `rgba(92, 207, 230, ${intensity})`;
        }),
        line: { width: 1, color: 'rgba(255, 255, 255, 0.2)' }
      },
      hovertemplate: '%{x}: %{y} occurrences<extra></extra>'
    };

    const layout = {
      paper_bgcolor: 'transparent',
      plot_bgcolor: 'transparent',
      font: { family: 'Inter, sans-serif', color: '#a09a8c' },
      margin: { t: 20, r: 20, b: 100, l: 50 },
      xaxis: {
        tickangle: -45,
        gridcolor: 'rgba(255, 255, 255, 0.05)'
      },
      yaxis: {
        title: 'Frequency',
        gridcolor: 'rgba(255, 255, 255, 0.05)'
      },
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

<div class="word-frequency-chart" bind:this={container}></div>

<style>
  .word-frequency-chart {
    width: 100%;
    height: 100%;
    min-height: 300px;
  }
</style>
