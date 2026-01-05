<script lang="ts">
  import { onMount } from 'svelte';
  import CredentialsForm from '$lib/components/spotify/CredentialsForm.svelte';
  import OAuthConnect from '$lib/components/spotify/OAuthConnect.svelte';
  import DateRangeSelector from '$lib/components/spotify/DateRangeSelector.svelte';
  import JsonUpload from '$lib/components/spotify/JsonUpload.svelte';
  import ProcessingStatus from '$lib/components/spotify/ProcessingStatus.svelte';
  import DailyPatternCard from '$lib/components/spotify/DailyPatternCard.svelte';
  import TemporalSynthesis from '$lib/components/spotify/TemporalSynthesis.svelte';
  import {
    spotifyConfigured,
    spotifyConnected,
    processingActive,
    dailyAnalyses,
    temporalSynthesis,
    checkSpotifyStatus,
    startProcessing,
    uploadJsonHistory,
    handleOAuthCallback
  } from '$lib/stores/spotify';

  let startDate = $state('');
  let endDate = $state('');
  let activeTab = $state<'api' | 'json'>('api');

  onMount(() => {
    // Handle OAuth callback params
    handleOAuthCallback();
    // Check current status
    checkSpotifyStatus();
  });

  async function handleStartProcessing() {
    await startProcessing(startDate || undefined, endDate || undefined);
  }

  async function handleJsonUpload(data: unknown[]) {
    await uploadJsonHistory(data, startDate || undefined, endDate || undefined);
  }
</script>

<div class="spotify-page animate-fade-in">
  <header class="page-header">
    <h1>Sonic Memory</h1>
    <p class="muted">Transform listening history into memory matter</p>
  </header>

  <div class="spotify-layout">
    <!-- Setup Section -->
    {#if !$spotifyConfigured}
      <section class="setup-section">
        <CredentialsForm />
      </section>
    {:else}
      <!-- Connection Section -->
      <section class="connection-section surface">
        <h3>Spotify Connection</h3>
        <OAuthConnect />
      </section>

      <!-- Source Selection -->
      <section class="source-section">
        <div class="tab-bar">
          <button
            class="tab-button"
            class:active={activeTab === 'api'}
            onclick={() => activeTab = 'api'}
          >
            Recent Plays (API)
          </button>
          <button
            class="tab-button"
            class:active={activeTab === 'json'}
            onclick={() => activeTab = 'json'}
          >
            Extended History (JSON)
          </button>
        </div>

        {#if activeTab === 'api'}
          <div class="tab-content surface">
            <p class="tab-description">
              Analyze your recent listening via Spotify API (last 50 tracks).
              Includes audio features like valence and energy.
            </p>

            {#if $spotifyConnected}
              <DateRangeSelector bind:startDate bind:endDate />

              <button
                class="process-button"
                onclick={handleStartProcessing}
                disabled={$processingActive}
              >
                {$processingActive ? 'Processing...' : 'Start Analysis'}
              </button>
            {:else}
              <p class="connect-prompt">Connect your Spotify account to use API mode.</p>
            {/if}
          </div>
        {:else}
          <div class="tab-content surface">
            <p class="tab-description">
              Upload your Extended Streaming History from Spotify's privacy dashboard.
              Covers full listening history but no audio features.
            </p>

            <JsonUpload onUpload={handleJsonUpload} />

            <div class="date-filter">
              <p class="filter-label">Optional: Filter by date range</p>
              <DateRangeSelector bind:startDate bind:endDate optional={true} />
            </div>
          </div>
        {/if}
      </section>
    {/if}

    <!-- Processing Status -->
    {#if $processingActive}
      <section class="status-section">
        <ProcessingStatus />
      </section>
    {/if}

    <!-- Temporal Synthesis -->
    {#if $temporalSynthesis}
      <section class="synthesis-section">
        <TemporalSynthesis report={$temporalSynthesis} />
      </section>
    {/if}

    <!-- Daily Patterns -->
    {#if $dailyAnalyses.length > 0}
      <section class="results-section">
        <h3>Daily Patterns</h3>
        <p class="results-count">{$dailyAnalyses.length} days analyzed</p>

        <div class="daily-grid">
          {#each $dailyAnalyses as analysis (analysis.date)}
            <DailyPatternCard {analysis} />
          {/each}
        </div>
      </section>
    {/if}
  </div>
</div>

<style>
  .spotify-page {
    max-width: 1200px;
    margin: 0 auto;
    padding: var(--space-6);
  }

  .page-header {
    margin-bottom: var(--space-8);
  }

  .page-header h1 {
    margin: 0 0 var(--space-2) 0;
    color: var(--text-primary);
  }

  .muted {
    color: var(--text-muted);
    margin: 0;
  }

  .spotify-layout {
    display: flex;
    flex-direction: column;
    gap: var(--space-6);
  }

  .setup-section,
  .connection-section {
    max-width: 500px;
  }

  .connection-section {
    padding: var(--space-5);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-lg);
  }

  .connection-section h3 {
    margin: 0 0 var(--space-4) 0;
    color: var(--text-primary);
    font-size: var(--text-lg);
  }

  .tab-bar {
    display: flex;
    gap: var(--space-2);
    margin-bottom: var(--space-4);
  }

  .tab-button {
    padding: var(--space-3) var(--space-5);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-secondary);
    font-size: var(--text-sm);
    cursor: pointer;
    transition: all var(--duration-normal) var(--ease-water);
  }

  .tab-button:hover {
    background: var(--surface-2);
    color: var(--text-primary);
  }

  .tab-button.active {
    background: var(--surface-2);
    border-color: var(--glow-teal);
    color: var(--glow-teal);
  }

  .tab-content {
    padding: var(--space-6);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-lg);
  }

  .tab-description {
    color: var(--text-secondary);
    font-size: var(--text-sm);
    margin: 0 0 var(--space-5) 0;
    line-height: 1.5;
  }

  .connect-prompt {
    color: var(--text-muted);
    font-size: var(--text-sm);
    font-style: italic;
  }

  .date-filter {
    margin-top: var(--space-5);
    padding-top: var(--space-5);
    border-top: 1px solid var(--border-subtle);
  }

  .filter-label {
    color: var(--text-muted);
    font-size: var(--text-xs);
    margin: 0 0 var(--space-3) 0;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }

  .process-button {
    margin-top: var(--space-5);
    padding: var(--space-3) var(--space-6);
    background: var(--glow-teal);
    border: none;
    border-radius: var(--radius-md);
    color: var(--void-0);
    font-weight: 500;
    cursor: pointer;
    transition: all var(--duration-normal) var(--ease-water);
  }

  .process-button:hover:not(:disabled) {
    background: var(--glow-cyan);
    box-shadow: var(--shadow-glow-md) var(--glow-cyan);
  }

  .process-button:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  .results-section h3 {
    margin: 0 0 var(--space-2) 0;
    color: var(--text-primary);
  }

  .results-count {
    margin: 0 0 var(--space-5) 0;
    color: var(--text-muted);
    font-size: var(--text-sm);
  }

  .daily-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
    gap: var(--space-4);
  }
</style>
