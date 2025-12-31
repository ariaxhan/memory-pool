<script lang="ts">
  import type { MemoryMatter } from '$lib/stores/matter';

  let { data }: { data: MemoryMatter[] } = $props();

  let displayLimit = $state(15);
  let expandedWord: string | null = $state(null);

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

  const fullWordData = $derived.by(() => {
    const wordStats: Record<string, {
      count: number;
      toxicitySum: number;
      nutrientSum: number;
      contexts: string[];
    }> = {};

    data.forEach(item => {
      const words = extractWords(item.raw);
      words.forEach(word => {
        if (!wordStats[word]) {
          wordStats[word] = { count: 0, toxicitySum: 0, nutrientSum: 0, contexts: [] };
        }
        wordStats[word].count++;
        wordStats[word].toxicitySum += item.toxicity;
        wordStats[word].nutrientSum += item.nutrient_density;
        if (wordStats[word].contexts.length < 3) {
          wordStats[word].contexts.push(item.raw.substring(0, 80));
        }
      });
    });

    return Object.entries(wordStats)
      .map(([word, stats]) => ({
        word,
        count: stats.count,
        avgToxicity: stats.toxicitySum / stats.count,
        avgNutrient: stats.nutrientSum / stats.count,
        valence: (stats.nutrientSum - stats.toxicitySum) / stats.count,
        contexts: stats.contexts
      }))
      .sort((a, b) => b.count - a.count);
  });

  const wordData = $derived(fullWordData.slice(0, displayLimit));
  const hasMore = $derived(fullWordData.length > displayLimit);
</script>

<div class="word-analysis">
  <div class="controls">
    <div class="limit-selector">
      <button
        class="limit-btn"
        class:active={displayLimit === 10}
        onclick={() => displayLimit = 10}
      >
        Top 10
      </button>
      <button
        class="limit-btn"
        class:active={displayLimit === 15}
        onclick={() => displayLimit = 15}
      >
        Top 15
      </button>
      <button
        class="limit-btn"
        class:active={displayLimit === 30}
        onclick={() => displayLimit = 30}
      >
        Top 30
      </button>
      <button
        class="limit-btn"
        class:active={displayLimit === 50}
        onclick={() => displayLimit = 50}
      >
        Top 50
      </button>
    </div>
  </div>

  <div class="word-list">
    {#each wordData as item, i}
      <div class="word-item" style="--valence-color: {
        item.valence > 1 ? '#41b5a0' :
        item.valence > 0 ? '#5ccfe6' :
        item.valence > -1 ? '#e6a959' : '#e65959'
      }">
        <div class="word-rank">{i + 1}</div>
        <div class="word-main">
          <div class="word-text">{item.word}</div>
          <div class="word-metrics">
            <span class="metric" title="Frequency">×{item.count}</span>
            <span class="metric" title="Avg Toxicity">T:{item.avgToxicity.toFixed(1)}</span>
            <span class="metric" title="Avg Nutrient">N:{item.avgNutrient.toFixed(1)}</span>
            <span class="metric valence" title="Emotional Valence">{item.valence > 0 ? '+' : ''}{item.valence.toFixed(1)}</span>
          </div>
        </div>
        <div class="word-bar">
          <div class="bar-fill" style="width: {(item.count / wordData[0].count) * 100}%"></div>
        </div>
      </div>
    {/each}
  </div>

  {#if hasMore}
    <div class="show-more">
      <span class="hint">Showing {displayLimit} of {fullWordData.length} words</span>
    </div>
  {/if}
</div>

<style>
  .word-analysis {
    width: 100%;
    height: 100%;
    overflow-y: auto;
    padding: var(--space-2);
    display: flex;
    flex-direction: column;
    gap: var(--space-3);
  }

  .controls {
    display: flex;
    justify-content: center;
    padding-bottom: var(--space-2);
    border-bottom: 1px solid var(--border-subtle);
  }

  .limit-selector {
    display: flex;
    gap: var(--space-1);
    background: var(--surface-2);
    padding: var(--space-1);
    border-radius: var(--radius-md);
  }

  .limit-btn {
    padding: var(--space-1) var(--space-3);
    background: transparent;
    border: 1px solid transparent;
    border-radius: var(--radius-sm);
    color: var(--text-secondary);
    font-size: var(--text-xs);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .limit-btn:hover {
    background: var(--surface-1);
    color: var(--text-primary);
  }

  .limit-btn.active {
    background: var(--glow-cyan);
    border-color: var(--glow-cyan);
    color: var(--void-0);
  }

  .word-list {
    display: flex;
    flex-direction: column;
    gap: var(--space-2);
  }

  .show-more {
    text-align: center;
    padding: var(--space-3);
    border-top: 1px solid var(--border-subtle);
  }

  .hint {
    font-size: var(--text-xs);
    color: var(--text-ghost);
  }

  .word-item {
    display: grid;
    grid-template-columns: 40px 1fr 100px;
    gap: var(--space-3);
    align-items: center;
    padding: var(--space-2) var(--space-3);
    background: var(--surface-1);
    border-left: 3px solid var(--valence-color);
    border-radius: var(--radius-sm);
    transition: all var(--duration-fast) var(--ease-water);
  }

  .word-item:hover {
    background: var(--surface-2);
    transform: translateX(4px);
  }

  .word-rank {
    font-family: var(--font-mono);
    font-size: var(--text-xs);
    color: var(--text-ghost);
    text-align: center;
  }

  .word-main {
    display: flex;
    flex-direction: column;
    gap: var(--space-1);
  }

  .word-text {
    font-size: var(--text-base);
    font-weight: 500;
    color: var(--text-primary);
  }

  .word-metrics {
    display: flex;
    gap: var(--space-2);
    font-family: var(--font-mono);
    font-size: var(--text-xs);
  }

  .metric {
    color: var(--text-secondary);
  }

  .metric.valence {
    color: var(--valence-color);
    font-weight: 600;
  }

  .word-bar {
    height: 24px;
    background: var(--surface-2);
    border-radius: var(--radius-sm);
    overflow: hidden;
    position: relative;
  }

  .bar-fill {
    height: 100%;
    background: var(--valence-color);
    opacity: 0.6;
    transition: width var(--duration-normal) var(--ease-water);
  }
</style>
