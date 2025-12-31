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
    'been', 'being', 'had', 'has', 'did', 'does', 'having', 'were', 'told', 'said', 'went', 'made'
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

    // Count words with emotional weighting
    const wordData: Record<string, { count: number; totalToxicity: number; totalNutrient: number }> = {};

    data.forEach(item => {
      const words = extractWords(item.raw);
      words.forEach(word => {
        if (!wordData[word]) {
          wordData[word] = { count: 0, totalToxicity: 0, totalNutrient: 0 };
        }
        wordData[word].count++;
        wordData[word].totalToxicity += item.toxicity;
        wordData[word].totalNutrient += item.nutrient_density;
      });
    });

    const sortedWords = Object.entries(wordData)
      .sort((a, b) => b[1].count - a[1].count)
      .slice(0, 50)
      .map(([word, stats]) => ({
        word,
        count: stats.count,
        avgToxicity: stats.totalToxicity / stats.count,
        avgNutrient: stats.totalNutrient / stats.count,
        emotionalWeight: (stats.totalNutrient - stats.totalToxicity) / stats.count
      }));

    if (sortedWords.length === 0) return;

    // Create scatter plot with word size based on count, color based on emotional weight
    const trace = {
      x: sortedWords.map((_, i) => Math.cos(i * 2 * Math.PI / sortedWords.length)),
      y: sortedWords.map((_, i) => Math.sin(i * 2 * Math.PI / sortedWords.length)),
      text: sortedWords.map(w => w.word),
      mode: 'text' as const,
      type: 'scatter' as const,
      textfont: {
        size: sortedWords.map(w => 10 + Math.sqrt(w.count) * 4),
        color: sortedWords.map(w => {
          // Color based on emotional weight: nutrient (cyan) vs toxicity (red)
          if (w.emotionalWeight > 1) return '#41b5a0'; // High nutrient
          if (w.emotionalWeight > 0) return '#5ccfe6'; // Positive
          if (w.emotionalWeight > -1) return '#e6a959'; // Mild toxicity
          return '#e65959'; // High toxicity
        })
      },
      hovertemplate: sortedWords.map(w =>
        `${w.word}<br>Count: ${w.count}<br>Avg Toxicity: ${w.avgToxicity.toFixed(1)}<br>Avg Nutrient: ${w.avgNutrient.toFixed(1)}<extra></extra>`
      )
    };

    const layout = {
      paper_bgcolor: 'transparent',
      plot_bgcolor: 'transparent',
      font: { family: 'Inter, sans-serif', color: '#a09a8c' },
      margin: { t: 20, r: 20, b: 20, l: 20 },
      xaxis: { visible: false, range: [-1.2, 1.2] },
      yaxis: { visible: false, range: [-1.2, 1.2] },
      showlegend: false,
      hovermode: 'closest' as const
    };

    await Plotly.default.newPlot(container, [trace], layout, {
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

<div class="emotional-word-cloud" bind:this={container}></div>

<style>
  .emotional-word-cloud {
    width: 100%;
    height: 100%;
    min-height: 400px;
  }
</style>
