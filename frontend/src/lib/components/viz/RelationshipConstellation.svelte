<script lang="ts">
  import { onMount } from 'svelte';
  import type { MemoryMatter } from '$lib/stores/matter';

  let { data, trackedNames = [] }: { data: MemoryMatter[], trackedNames?: string[] } = $props();

  let container: HTMLDivElement;

  // Common family/relationship terms that are always tracked
  const FAMILY_TERMS = new Set([
    'mom', 'dad', 'grandma', 'grandpa', 'sister', 'brother',
    'aunt', 'uncle', 'cousin', 'partner', 'spouse', 'friend'
  ]);

  // Merge tracked names with family terms
  function getTrackedNames(): Set<string> {
    const tracked = new Set<string>(FAMILY_TERMS);
    trackedNames.forEach(name => {
      if (name && name.trim()) {
        tracked.add(name.trim().toLowerCase());
      }
    });
    return tracked;
  }

  // Names that need capitalization check (common words that are also names)
  const CAPITALIZED_ONLY = new Set(['will', 'hope', 'grace', 'faith', 'joy']);

  function extractNames(text: string, tags: string): Set<string> {
    const names = new Set<string>();
    const allText = text + ' ' + tags;
    const allTextLower = allText.toLowerCase();
    const trackedSet = getTrackedNames();

    trackedSet.forEach(name => {
      const regex = new RegExp(`\\b${name}\\b`, 'i');
      if (regex.test(allTextLower)) {
        names.add(name);
      }
    });

    // Handle capitalized-only names with case sensitivity
    CAPITALIZED_ONLY.forEach(name => {
      const regex = new RegExp(`\\b${name.charAt(0).toUpperCase() + name.slice(1)}\\b`);
      if (regex.test(allText)) {
        names.add(name);
      }
    });

    return names;
  }

  async function renderChart() {
    if (!data || data.length === 0) return;

    const Plotly = await import('plotly.js-dist-min');

    // Collect person statistics
    const personStats: Record<string, {
      count: number;
      totalToxicity: number;
      totalNutrient: number;
      entries: MemoryMatter[];
    }> = {};

    data.forEach(item => {
      const names = extractNames(item.raw, item.tags);
      names.forEach(name => {
        if (!personStats[name]) {
          personStats[name] = { count: 0, totalToxicity: 0, totalNutrient: 0, entries: [] };
        }
        personStats[name].count++;
        personStats[name].totalToxicity += item.toxicity;
        personStats[name].totalNutrient += item.nutrient_density;
        personStats[name].entries.push(item);
      });
    });

    const people = Object.entries(personStats)
      .filter(([_, stats]) => stats.count >= 2)
      .sort((a, b) => b[1].count - a[1].count)
      .slice(0, 20)
      .map(([name, stats]) => ({
        name,
        count: stats.count,
        avgToxicity: stats.totalToxicity / stats.count,
        avgNutrient: stats.totalNutrient / stats.count,
        emotionalValence: (stats.totalNutrient - stats.totalToxicity) / stats.count
      }));

    if (people.length === 0) return;

    // Position based on emotional valence (x) and frequency (y)
    const trace = {
      x: people.map(p => p.emotionalValence),
      y: people.map(p => p.count),
      text: people.map(p => p.name),
      mode: 'markers+text' as const,
      type: 'scatter' as const,
      marker: {
        size: people.map(p => 15 + Math.sqrt(p.count) * 5),
        color: people.map(p => {
          if (p.emotionalValence > 1) return '#41b5a0';
          if (p.emotionalValence > 0) return '#5ccfe6';
          if (p.emotionalValence > -1) return '#e6a959';
          return '#e65959';
        }),
        line: { width: 2, color: 'rgba(255, 255, 255, 0.3)' }
      },
      textposition: 'top center' as const,
      textfont: { size: 11, color: '#e4e0d6', family: 'Inter, sans-serif' },
      hovertemplate: people.map(p =>
        `${p.name}<br>Mentions: ${p.count}<br>Avg Toxicity: ${p.avgToxicity.toFixed(1)}<br>Avg Nutrient: ${p.avgNutrient.toFixed(1)}<br>Valence: ${p.emotionalValence.toFixed(1)}<extra></extra>`
      )
    };

    // Add quadrant lines
    const shapes = [
      { type: 'line' as const, x0: 0, x1: 0, y0: 0, y1: Math.max(...people.map(p => p.count)) + 2, line: { color: 'rgba(255, 255, 255, 0.2)', width: 1, dash: 'dot' as const } }
    ];

    const layout = {
      paper_bgcolor: 'transparent',
      plot_bgcolor: 'transparent',
      font: { family: 'Inter, sans-serif', color: '#a09a8c' },
      margin: { t: 40, r: 40, b: 60, l: 60 },
      xaxis: {
        title: 'Emotional Valence (Nutrient - Toxicity)',
        gridcolor: 'rgba(255, 255, 255, 0.05)',
        zeroline: true,
        zerolinecolor: 'rgba(255, 255, 255, 0.2)'
      },
      yaxis: {
        title: 'Frequency (mentions)',
        gridcolor: 'rgba(255, 255, 255, 0.05)'
      },
      shapes,
      showlegend: false,
      hovermode: 'closest' as const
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

<div class="relationship-constellation" bind:this={container}></div>

<style>
  .relationship-constellation {
    width: 100%;
    height: 100%;
    min-height: 350px;
  }
</style>
