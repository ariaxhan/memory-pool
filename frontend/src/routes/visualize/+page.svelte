<script lang="ts">
  import { onMount } from 'svelte';
  import Timeline from '$lib/components/viz/Timeline.svelte';
  import Heatmap from '$lib/components/viz/Heatmap.svelte';
  import Scatter from '$lib/components/viz/Scatter.svelte';
  import TagNetwork from '$lib/components/viz/TagNetwork.svelte';
  import SynthesisGraph from '$lib/components/viz/SynthesisGraph.svelte';
  import WordFrequency from '$lib/components/viz/WordFrequency.svelte';
  import MemoryInsights from '$lib/components/viz/MemoryInsights.svelte';
  import AttentionQueue from '$lib/components/viz/AttentionQueue.svelte';
  import PatternBreakdown from '$lib/components/viz/PatternBreakdown.svelte';
  import EmotionalWordCloud from '$lib/components/viz/EmotionalWordCloud.svelte';
  import PatternNetwork from '$lib/components/viz/PatternNetwork.svelte';
  import EmotionalTrajectory from '$lib/components/viz/EmotionalTrajectory.svelte';
  import RelationshipConstellation from '$lib/components/viz/RelationshipConstellation.svelte';
  import SynthesisAnalytics from '$lib/components/viz/SynthesisAnalytics.svelte';
  import TemporalHeatmap from '$lib/components/viz/TemporalHeatmap.svelte';
  import { matter, fetchMatter } from '$lib/stores/matter';
  import { synthesis, fetchSynthesis } from '$lib/stores/synthesis';

  let isLoading = $state(true);
  let expandedChart = $state<string | null>(null);

  onMount(async () => {
    await Promise.all([fetchMatter({}), fetchSynthesis()]);
    isLoading = false;
  });

  function VizCard(id: string, title: string, component: any, wide = false) {
    return { id, title, component, wide };
  }
</script>

<div class="visualize-page animate-fade-in">
  <header class="page-header">
    <h1>Visualize</h1>
    <p class="muted">Patterns and connections in the pool</p>
  </header>

  {#if isLoading}
    <div class="loading-state">
      <div class="sonar-ping"></div>
      <p class="muted">Mapping the depths...</p>
    </div>
  {:else if $matter.length === 0}
    <div class="empty-state">
      <span class="empty-icon">◎</span>
      <h3>Nothing to visualize</h3>
      <p class="muted">Import memory matter to see patterns emerge</p>
    </div>
  {:else}
    <div class="viz-container" class:has-expanded={expandedChart !== null}>

      <!-- TEMPORAL ANALYSIS -->
      <section class="viz-section">
        <h2 class="section-title">Temporal Analysis</h2>
        <div class="viz-grid">
          <div
            class="viz-card surface"
            class:expanded={expandedChart === 'trajectory'}
            class:hidden={expandedChart !== null && expandedChart !== 'trajectory'}
          >
            <div class="viz-header">
              <h3>Emotional Trajectory</h3>
              <button class="expand-button" onclick={() => expandedChart = expandedChart === 'trajectory' ? null : 'trajectory'}>
                {expandedChart === 'trajectory' ? '✕' : '⤢'}
              </button>
            </div>
            <div class="viz-content">
              <EmotionalTrajectory data={$matter} />
            </div>
          </div>

          <div
            class="viz-card surface"
            class:expanded={expandedChart === 'temporal'}
            class:hidden={expandedChart !== null && expandedChart !== 'temporal'}
          >
            <div class="viz-header">
              <h3>Activity Heatmap</h3>
              <button class="expand-button" onclick={() => expandedChart = expandedChart === 'temporal' ? null : 'temporal'}>
                {expandedChart === 'temporal' ? '✕' : '⤢'}
              </button>
            </div>
            <div class="viz-content">
              <TemporalHeatmap data={$matter} />
            </div>
          </div>

          <div
            class="viz-card surface wide"
            class:expanded={expandedChart === 'heatmap'}
            class:hidden={expandedChart !== null && expandedChart !== 'heatmap'}
          >
            <div class="viz-header">
              <h3>Layer Activity Over Time</h3>
              <button class="expand-button" onclick={() => expandedChart = expandedChart === 'heatmap' ? null : 'heatmap'}>
                {expandedChart === 'heatmap' ? '✕' : '⤢'}
              </button>
            </div>
            <div class="viz-content">
              <Heatmap data={$matter} />
            </div>
          </div>
        </div>
      </section>

      <!-- TEXT & PATTERN ANALYSIS -->
      <section class="viz-section">
        <h2 class="section-title">Text & Pattern Analysis</h2>
        <div class="viz-grid">
          <div
            class="viz-card surface"
            class:expanded={expandedChart === 'wordcloud'}
            class:hidden={expandedChart !== null && expandedChart !== 'wordcloud'}
          >
            <div class="viz-header">
              <h3>Emotional Word Cloud</h3>
              <button class="expand-button" onclick={() => expandedChart = expandedChart === 'wordcloud' ? null : 'wordcloud'}>
                {expandedChart === 'wordcloud' ? '✕' : '⤢'}
              </button>
            </div>
            <div class="viz-content">
              <EmotionalWordCloud data={$matter} />
            </div>
          </div>

          <div
            class="viz-card surface"
            class:expanded={expandedChart === 'words'}
            class:hidden={expandedChart !== null && expandedChart !== 'words'}
          >
            <div class="viz-header">
              <h3>Word Frequency</h3>
              <button class="expand-button" onclick={() => expandedChart = expandedChart === 'words' ? null : 'words'}>
                {expandedChart === 'words' ? '✕' : '⤢'}
              </button>
            </div>
            <div class="viz-content">
              <WordFrequency data={$matter} />
            </div>
          </div>

          <div
            class="viz-card surface"
            class:expanded={expandedChart === 'patternnet'}
            class:hidden={expandedChart !== null && expandedChart !== 'patternnet'}
          >
            <div class="viz-header">
              <h3>Pattern Network</h3>
              <button class="expand-button" onclick={() => expandedChart = expandedChart === 'patternnet' ? null : 'patternnet'}>
                {expandedChart === 'patternnet' ? '✕' : '⤢'}
              </button>
            </div>
            <div class="viz-content">
              <PatternNetwork data={$matter} />
            </div>
          </div>

          <div
            class="viz-card surface"
            class:expanded={expandedChart === 'tags'}
            class:hidden={expandedChart !== null && expandedChart !== 'tags'}
          >
            <div class="viz-header">
              <h3>Tag Network</h3>
              <button class="expand-button" onclick={() => expandedChart = expandedChart === 'tags' ? null : 'tags'}>
                {expandedChart === 'tags' ? '✕' : '⤢'}
              </button>
            </div>
            <div class="viz-content">
              <TagNetwork data={$matter} />
            </div>
          </div>
        </div>
      </section>

      <!-- EMOTIONAL LANDSCAPE -->
      <section class="viz-section">
        <h2 class="section-title">Emotional Landscape</h2>
        <div class="viz-grid">
          <div
            class="viz-card surface"
            class:expanded={expandedChart === 'scatter'}
            class:hidden={expandedChart !== null && expandedChart !== 'scatter'}
          >
            <div class="viz-header">
              <h3>Toxicity vs Nutrient</h3>
              <button class="expand-button" onclick={() => expandedChart = expandedChart === 'scatter' ? null : 'scatter'}>
                {expandedChart === 'scatter' ? '✕' : '⤢'}
              </button>
            </div>
            <div class="viz-content">
              <Scatter data={$matter} />
            </div>
          </div>

          <div
            class="viz-card surface"
            class:expanded={expandedChart === 'relationships'}
            class:hidden={expandedChart !== null && expandedChart !== 'relationships'}
          >
            <div class="viz-header">
              <h3>Relationship Constellation</h3>
              <button class="expand-button" onclick={() => expandedChart = expandedChart === 'relationships' ? null : 'relationships'}>
                {expandedChart === 'relationships' ? '✕' : '⤢'}
              </button>
            </div>
            <div class="viz-content">
              <RelationshipConstellation data={$matter} />
            </div>
          </div>
        </div>
      </section>

      <!-- SYNTHESIS -->
      <section class="viz-section">
        <h2 class="section-title">Synthesis</h2>
        <div class="viz-grid">
          <div
            class="viz-card surface"
            class:expanded={expandedChart === 'synthanalytics'}
            class:hidden={expandedChart !== null && expandedChart !== 'synthanalytics'}
          >
            <div class="viz-header">
              <h3>Synthesis Analytics</h3>
              <button class="expand-button" onclick={() => expandedChart = expandedChart === 'synthanalytics' ? null : 'synthanalytics'}>
                {expandedChart === 'synthanalytics' ? '✕' : '⤢'}
              </button>
            </div>
            <div class="viz-content">
              <SynthesisAnalytics data={$synthesis} />
            </div>
          </div>

          <div
            class="viz-card surface"
            class:expanded={expandedChart === 'synthesis'}
            class:hidden={expandedChart !== null && expandedChart !== 'synthesis'}
          >
            <div class="viz-header">
              <h3>Synthesis Flow</h3>
              <button class="expand-button" onclick={() => expandedChart = expandedChart === 'synthesis' ? null : 'synthesis'}>
                {expandedChart === 'synthesis' ? '✕' : '⤢'}
              </button>
            </div>
            <div class="viz-content">
              <SynthesisGraph matter={$matter} synthesis={$synthesis} />
            </div>
          </div>
        </div>
      </section>

      <!-- ACTIONABLE INSIGHTS -->
      <section class="viz-section">
        <h2 class="section-title">Actionable Insights</h2>
        <div class="viz-grid">
          <div
            class="viz-card surface"
            class:expanded={expandedChart === 'insights'}
            class:hidden={expandedChart !== null && expandedChart !== 'insights'}
          >
            <div class="viz-header">
              <h3>High-Value Insights</h3>
              <button class="expand-button" onclick={() => expandedChart = expandedChart === 'insights' ? null : 'insights'}>
                {expandedChart === 'insights' ? '✕' : '⤢'}
              </button>
            </div>
            <div class="viz-content">
              <MemoryInsights data={$matter} />
            </div>
          </div>

          <div
            class="viz-card surface"
            class:expanded={expandedChart === 'attention'}
            class:hidden={expandedChart !== null && expandedChart !== 'attention'}
          >
            <div class="viz-header">
              <h3>Attention Queue</h3>
              <button class="expand-button" onclick={() => expandedChart = expandedChart === 'attention' ? null : 'attention'}>
                {expandedChart === 'attention' ? '✕' : '⤢'}
              </button>
            </div>
            <div class="viz-content">
              <AttentionQueue data={$matter} />
            </div>
          </div>

          <div
            class="viz-card surface wide"
            class:expanded={expandedChart === 'patterns'}
            class:hidden={expandedChart !== null && expandedChart !== 'patterns'}
          >
            <div class="viz-header">
              <h3>Pattern Breakdown</h3>
              <button class="expand-button" onclick={() => expandedChart = expandedChart === 'patterns' ? null : 'patterns'}>
                {expandedChart === 'patterns' ? '✕' : '⤢'}
              </button>
            </div>
            <div class="viz-content">
              <PatternBreakdown data={$matter} />
            </div>
          </div>
        </div>
      </section>

    </div>
  {/if}
</div>

<style>
  .visualize-page {
    max-width: 1600px;
    margin: 0 auto;
    padding-bottom: var(--space-12);
  }

  .page-header {
    margin-bottom: var(--space-8);
  }

  .page-header h1 {
    margin-bottom: var(--space-2);
  }

  .loading-state,
  .empty-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: var(--space-16);
    text-align: center;
  }

  .sonar-ping {
    width: 60px;
    height: 60px;
    border-radius: 50%;
    border: 2px solid var(--glow-cyan);
    animation: sonar-ping 2s var(--ease-out) infinite;
    margin-bottom: var(--space-4);
  }

  .empty-icon {
    font-size: 48px;
    color: var(--text-ghost);
    margin-bottom: var(--space-4);
  }

  .empty-state h3 {
    margin-bottom: var(--space-2);
    color: var(--text-secondary);
  }

  .viz-container {
    display: flex;
    flex-direction: column;
    gap: var(--space-10);
  }

  .viz-container.has-expanded {
    display: block;
  }

  .viz-section {
    display: flex;
    flex-direction: column;
    gap: var(--space-4);
  }

  .section-title {
    font-size: var(--text-base);
    font-weight: 600;
    letter-spacing: var(--tracking-wide);
    text-transform: uppercase;
    color: var(--text-primary);
    padding-bottom: var(--space-2);
    border-bottom: 1px solid var(--border-subtle);
  }

  .viz-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: var(--space-6);
  }

  .viz-card {
    padding: var(--space-4);
    transition: all var(--duration-normal) var(--ease-water);
  }

  .viz-card.wide {
    grid-column: 1 / -1;
  }

  .viz-card.hidden {
    display: none;
  }

  .viz-card.expanded {
    position: fixed;
    inset: var(--space-4);
    z-index: 100;
    background: var(--void-1);
    border: 1px solid var(--border-visible);
    border-radius: var(--radius-lg);
    display: flex;
    flex-direction: column;
  }

  .viz-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: var(--space-4);
  }

  .viz-header h3 {
    font-size: var(--text-sm);
    font-weight: 500;
    letter-spacing: var(--tracking-wide);
    text-transform: uppercase;
    color: var(--text-secondary);
  }

  .expand-button {
    width: 28px;
    height: 28px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    color: var(--text-secondary);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .expand-button:hover {
    background: var(--surface-2);
    color: var(--text-primary);
  }

  .viz-content {
    flex: 1;
    min-height: 300px;
    position: relative;
  }

  .viz-card.expanded .viz-content {
    min-height: 0;
  }

  @media (max-width: 900px) {
    .viz-grid {
      grid-template-columns: 1fr;
    }

    .viz-card.wide {
      grid-column: 1;
    }
  }
</style>
