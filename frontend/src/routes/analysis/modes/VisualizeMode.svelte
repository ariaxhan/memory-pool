<script lang="ts">
  import { onMount } from 'svelte';
  import Heatmap from '$lib/components/viz/Heatmap.svelte';
  import MemoryInsights from '$lib/components/viz/MemoryInsights.svelte';
  import AttentionQueue from '$lib/components/viz/AttentionQueue.svelte';
  import PatternBreakdown from '$lib/components/viz/PatternBreakdown.svelte';
  import EmotionalTrajectory from '$lib/components/viz/EmotionalTrajectory.svelte';
  import RelationshipConstellation from '$lib/components/viz/RelationshipConstellation.svelte';
  import SynthesisAnalytics from '$lib/components/viz/SynthesisAnalytics.svelte';
  import TemporalHeatmap from '$lib/components/viz/TemporalHeatmap.svelte';
  import WordAnalysis from '$lib/components/viz/WordAnalysis.svelte';
  import PatternTimeline from '$lib/components/viz/PatternTimeline.svelte';
  import EmotionalQuadrants from '$lib/components/viz/EmotionalQuadrants.svelte';
  import MemoryConnections from '$lib/components/viz/MemoryConnections.svelte';
  import DecayProgression from '$lib/components/viz/DecayProgression.svelte';
  import VizFilterBar from '$lib/components/viz/VizFilterBar.svelte';
  import MemoryDetailModal from '$lib/components/viz/MemoryDetailModal.svelte';
  import MemoryTimeline from '$lib/components/viz/MemoryTimeline.svelte';
  import MemoryCalendar from '$lib/components/viz/MemoryCalendar.svelte';
  import LayerCooccurrence from '$lib/components/viz/LayerCooccurrence.svelte';
  import TagCloud from '$lib/components/viz/TagCloud.svelte';
  import PeakMoments from '$lib/components/viz/PeakMoments.svelte';
  import { matter, fetchMatter } from '$lib/stores/matter';
  import { synthesis, fetchSynthesis } from '$lib/stores/synthesis';
  import { vizFilters, filterMemoryMatter } from '$lib/stores/vizFilters';

  let isLoading = $state(true);
  let expandedChart = $state<string | null>(null);
  let activeTab = $state<'overview' | 'temporal' | 'patterns' | 'emotional' | 'connections' | 'insights'>('overview');
  let selectedMemory = $state<typeof filteredMatter[0] | null>(null);

  // Filter data based on viz filters
  const filteredMatter = $derived($filterMemoryMatter($matter));

  onMount(async () => {
    await Promise.all([fetchMatter({}), fetchSynthesis()]);
    isLoading = false;
  });

  function handleMemoryClick(id: string) {
    const memory = filteredMatter.find(m => m.id === id);
    if (memory) {
      selectedMemory = memory;
    }
  }

  function handleDateClick(date: string) {
    // Filter to show only memories from this date
    const memories = filteredMatter.filter(m => m.timestamp_actual === date);
    if (memories.length > 0) {
      selectedMemory = memories[0];
    }
  }

  const tabs = [
    { id: 'overview' as const, label: 'Overview', icon: '◉' },
    { id: 'temporal' as const, label: 'Temporal', icon: '◷' },
    { id: 'patterns' as const, label: 'Patterns & Text', icon: '◈' },
    { id: 'emotional' as const, label: 'Emotional', icon: '◇' },
    { id: 'connections' as const, label: 'Connections', icon: '◬' },
    { id: 'insights' as const, label: 'Insights', icon: '◆' }
  ];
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
    <VizFilterBar />

    {#if filteredMatter.length === 0}
      <div class="empty-state">
        <span class="empty-icon">◎</span>
        <h3>No data matches filters</h3>
        <p class="muted">Try adjusting your filters</p>
      </div>
    {:else}
      <!-- Tab Navigation -->
      <div class="tabs">
        {#each tabs as tab}
          <button
            class="tab"
            class:active={activeTab === tab.id}
            onclick={() => activeTab = tab.id}
          >
            <span class="tab-icon">{tab.icon}</span>
            <span class="tab-label">{tab.label}</span>
          </button>
        {/each}
      </div>

      <!-- Tab Content -->
      <div class="tab-content">

        <!-- OVERVIEW TAB -->
        {#if activeTab === 'overview'}
          <div class="viz-grid">
            <div
              class="viz-card surface wide"
              class:expanded={expandedChart === 'timeline'}
              class:hidden={expandedChart !== null && expandedChart !== 'timeline'}
            >
              <div class="viz-header">
                <h3>Memory Timeline</h3>
                <button class="expand-button" onclick={() => expandedChart = expandedChart === 'timeline' ? null : 'timeline'}>
                  {expandedChart === 'timeline' ? '✕' : '⤢'}
                </button>
              </div>
              <div class="viz-content">
                <MemoryTimeline data={filteredMatter} onMemoryClick={handleMemoryClick} />
              </div>
            </div>

            <div
              class="viz-card surface"
              class:expanded={expandedChart === 'calendar'}
              class:hidden={expandedChart !== null && expandedChart !== 'calendar'}
            >
              <div class="viz-header">
                <h3>Memory Calendar</h3>
                <button class="expand-button" onclick={() => expandedChart = expandedChart === 'calendar' ? null : 'calendar'}>
                  {expandedChart === 'calendar' ? '✕' : '⤢'}
                </button>
              </div>
              <div class="viz-content">
                <MemoryCalendar data={filteredMatter} onDateClick={handleDateClick} />
              </div>
            </div>

            <div
              class="viz-card surface"
              class:expanded={expandedChart === 'peaks'}
              class:hidden={expandedChart !== null && expandedChart !== 'peaks'}
            >
              <div class="viz-header">
                <h3>Peak Moments</h3>
                <button class="expand-button" onclick={() => expandedChart = expandedChart === 'peaks' ? null : 'peaks'}>
                  {expandedChart === 'peaks' ? '✕' : '⤢'}
                </button>
              </div>
              <div class="viz-content">
                <PeakMoments data={filteredMatter} onMemoryClick={handleMemoryClick} />
              </div>
            </div>

            <div
              class="viz-card surface"
              class:expanded={expandedChart === 'layers'}
              class:hidden={expandedChart !== null && expandedChart !== 'layers'}
            >
              <div class="viz-header">
                <h3>Layer Co-occurrence</h3>
                <button class="expand-button" onclick={() => expandedChart = expandedChart === 'layers' ? null : 'layers'}>
                  {expandedChart === 'layers' ? '✕' : '⤢'}
                </button>
              </div>
              <div class="viz-content">
                <LayerCooccurrence data={filteredMatter} onMemoryClick={handleMemoryClick} />
              </div>
            </div>

            <div
              class="viz-card surface wide"
              class:expanded={expandedChart === 'tagcloud'}
              class:hidden={expandedChart !== null && expandedChart !== 'tagcloud'}
            >
              <div class="viz-header">
                <h3>Tag Cloud</h3>
                <button class="expand-button" onclick={() => expandedChart = expandedChart === 'tagcloud' ? null : 'tagcloud'}>
                  {expandedChart === 'tagcloud' ? '✕' : '⤢'}
                </button>
              </div>
              <div class="viz-content">
                <TagCloud data={filteredMatter} />
              </div>
            </div>
          </div>
        {/if}

        <!-- TEMPORAL TAB -->
        {#if activeTab === 'temporal'}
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
                <EmotionalTrajectory data={filteredMatter} />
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
                <TemporalHeatmap data={filteredMatter} />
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
                <Heatmap data={filteredMatter} />
              </div>
            </div>

            <div
              class="viz-card surface wide"
              class:expanded={expandedChart === 'decay'}
              class:hidden={expandedChart !== null && expandedChart !== 'decay'}
            >
              <div class="viz-header">
                <h3>Decay Progression</h3>
                <button class="expand-button" onclick={() => expandedChart = expandedChart === 'decay' ? null : 'decay'}>
                  {expandedChart === 'decay' ? '✕' : '⤢'}
                </button>
              </div>
              <div class="viz-content">
                <DecayProgression data={filteredMatter} />
              </div>
            </div>
          </div>
        {/if}

        <!-- PATTERNS & TEXT TAB -->
        {#if activeTab === 'patterns'}
          <div class="viz-grid">
            <div
              class="viz-card surface"
              class:expanded={expandedChart === 'words'}
              class:hidden={expandedChart !== null && expandedChart !== 'words'}
            >
              <div class="viz-header">
                <h3>Word Analysis</h3>
                <button class="expand-button" onclick={() => expandedChart = expandedChart === 'words' ? null : 'words'}>
                  {expandedChart === 'words' ? '✕' : '⤢'}
                </button>
              </div>
              <div class="viz-content">
                <WordAnalysis data={filteredMatter} />
              </div>
            </div>

            <div
              class="viz-card surface"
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
                <PatternBreakdown data={filteredMatter} />
              </div>
            </div>

            <div
              class="viz-card surface wide"
              class:expanded={expandedChart === 'patterntimeline'}
              class:hidden={expandedChart !== null && expandedChart !== 'patterntimeline'}
            >
              <div class="viz-header">
                <h3>Pattern Evolution Over Time</h3>
                <button class="expand-button" onclick={() => expandedChart = expandedChart === 'patterntimeline' ? null : 'patterntimeline'}>
                  {expandedChart === 'patterntimeline' ? '✕' : '⤢'}
                </button>
              </div>
              <div class="viz-content">
                <PatternTimeline data={filteredMatter} />
              </div>
            </div>
          </div>
        {/if}

        <!-- EMOTIONAL TAB -->
        {#if activeTab === 'emotional'}
          <div class="viz-grid">
            <div
              class="viz-card surface"
              class:expanded={expandedChart === 'quadrants'}
              class:hidden={expandedChart !== null && expandedChart !== 'quadrants'}
            >
              <div class="viz-header">
                <h3>Emotional Quadrants</h3>
                <button class="expand-button" onclick={() => expandedChart = expandedChart === 'quadrants' ? null : 'quadrants'}>
                  {expandedChart === 'quadrants' ? '✕' : '⤢'}
                </button>
              </div>
              <div class="viz-content">
                <EmotionalQuadrants data={filteredMatter} onMemoryClick={handleMemoryClick} />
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
                <RelationshipConstellation data={filteredMatter} />
              </div>
            </div>
          </div>
        {/if}

        <!-- CONNECTIONS & SYNTHESIS TAB -->
        {#if activeTab === 'connections'}
          <div class="viz-grid">
            <div
              class="viz-card surface"
              class:expanded={expandedChart === 'connections'}
              class:hidden={expandedChart !== null && expandedChart !== 'connections'}
            >
              <div class="viz-header">
                <h3>Memory Connections</h3>
                <button class="expand-button" onclick={() => expandedChart = expandedChart === 'connections' ? null : 'connections'}>
                  {expandedChart === 'connections' ? '✕' : '⤢'}
                </button>
              </div>
              <div class="viz-content">
                <MemoryConnections data={filteredMatter} />
              </div>
            </div>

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
          </div>
        {/if}

        <!-- INSIGHTS TAB -->
        {#if activeTab === 'insights'}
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
                <MemoryInsights data={filteredMatter} />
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
                <AttentionQueue data={filteredMatter} />
              </div>
            </div>
          </div>
        {/if}
      </div>
    {/if}
  {/if}
</div>

<MemoryDetailModal memory={selectedMemory} onClose={() => selectedMemory = null} />

<style>
  .visualize-page {
    max-width: 100%;
    width: 100%;
    margin: 0 auto;
    padding-bottom: var(--space-12);
    overflow-x: hidden;
  }

  .page-header {
    margin-bottom: var(--space-6);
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

  /* Tabs */
  .tabs {
    display: flex;
    gap: var(--space-1);
    margin-bottom: var(--space-6);
    border-bottom: 2px solid var(--border-subtle);
    overflow-x: auto;
  }

  .tab {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    padding: var(--space-3) var(--space-4);
    background: none;
    border: none;
    border-bottom: 2px solid transparent;
    margin-bottom: -2px;
    color: var(--text-secondary);
    font-size: var(--text-sm);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
    white-space: nowrap;
  }

  .tab:hover {
    color: var(--text-primary);
    background: var(--surface-1);
  }

  .tab.active {
    color: var(--glow-cyan);
    border-bottom-color: var(--glow-cyan);
  }

  .tab-icon {
    font-size: var(--text-lg);
  }

  /* Tab Content */
  .tab-content {
    min-height: 500px;
    width: 100%;
    max-width: 100%;
    overflow-x: hidden;
  }

  .viz-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: var(--space-6);
    width: 100%;
    max-width: 100%;
    overflow: hidden;
  }

  .viz-card {
    padding: var(--space-4);
    transition: all var(--duration-normal) var(--ease-water);
    overflow: hidden;
    min-width: 0;
  }

  .viz-card.wide {
    grid-column: 1 / -1;
  }

  .viz-card.hidden {
    display: none;
  }

  .viz-card.expanded {
    position: fixed;
    top: var(--space-4);
    right: var(--space-4);
    bottom: var(--space-4);
    left: calc(240px + var(--space-4));
    z-index: 100;
    background: var(--void-1);
    border: 1px solid var(--border-visible);
    border-radius: var(--radius-lg);
    display: flex;
    flex-direction: column;
  }

  @media (max-width: 1024px) {
    .viz-card.expanded {
      left: var(--space-4);
      top: calc(var(--space-16) + var(--space-4));
    }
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
    overflow: hidden;
    width: 100%;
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

    .tabs {
      gap: 0;
    }

    .tab {
      flex: 1;
      justify-content: center;
      padding: var(--space-2) var(--space-2);
    }

    .tab-label {
      display: none;
    }

    .tab-icon {
      font-size: var(--text-xl);
    }
  }
</style>
