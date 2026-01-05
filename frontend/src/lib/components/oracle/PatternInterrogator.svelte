<script lang="ts">
  import OracleResponse from './OracleResponse.svelte';
  import {
    oracleStats,
    oracleResponse,
    oracleLoading,
    oracleError,
    runPatternAnalysis,
    ORACLE_MODES
  } from '$lib/stores/oracle';

  const modeConfig = ORACLE_MODES.find((m) => m.id === 'pattern')!;

  let selectedPattern = $state('');
  let comparePeople = $state(false);

  let sortedPatterns = $derived(
    $oracleStats?.patterns?.sort((a, b) => b.count - a.count) || []
  );

  async function handleAnalyze() {
    if (selectedPattern) {
      await runPatternAnalysis(selectedPattern, comparePeople);
    }
  }
</script>

<div class="pattern-interrogator">
  <div class="mystical-intro">
    <p class="intro-text">
      ✦ The patterns reveal themselves ✦
    </p>
    <p class="intro-hint">
      Choose a pattern to interrogate its contradictions and evolutions
    </p>
  </div>

  <!-- Pattern Grid -->
  <div class="patterns-constellation">
    {#each sortedPatterns.slice(0, 18) as pattern, index}
      <button
        class="pattern-orb"
        class:selected={selectedPattern === pattern.tag}
        class:glowing={selectedPattern === pattern.tag}
        style="--orb-delay: {index * 30}ms; --orb-size: {Math.min(1 + pattern.count / 20, 2)}"
        onclick={() => (selectedPattern = pattern.tag)}
      >
        <div class="orb-inner">
          <span class="orb-symbol">◈</span>
          <span class="orb-name">{pattern.tag.replace('pattern:', '')}</span>
          <span class="orb-count">{pattern.count}</span>
        </div>
      </button>
    {/each}
  </div>

  {#if selectedPattern}
    {@const pattern = sortedPatterns.find((p) => p.tag === selectedPattern)}
    {#if pattern}
      <div class="pattern-revelation">
        <div class="revelation-header">
          <h3 class="revelation-title">{pattern.tag.replace('pattern:', '')}</h3>
          <div class="revelation-meta">
            <span class="meta-item">
              <span class="meta-icon">◈</span>
              {pattern.count} occurrences
            </span>
            {#if pattern.people.length > 0}
              <span class="meta-item">
                <span class="meta-icon">◆</span>
                {pattern.people.join(', ')}
              </span>
            {/if}
          </div>
        </div>

        <div class="revelation-controls">
          <label class="mystical-toggle">
            <input type="checkbox" bind:checked={comparePeople} />
            <span class="toggle-label">
              <span class="toggle-icon">{comparePeople ? '◉' : '○'}</span>
              Compare across entities
            </span>
          </label>

          <button
            class="interrogate-btn"
            onclick={handleAnalyze}
            disabled={$oracleLoading}
          >
            {#if $oracleLoading}
              <span class="btn-spinner">◌</span>
              Channeling...
            {:else}
              <span class="btn-icon">✦</span>
              Interrogate Pattern
            {/if}
          </button>
        </div>
      </div>
    {/if}
  {/if}

  <div class="response-section">
    <OracleResponse
      response={$oracleResponse}
      loading={$oracleLoading}
      error={$oracleError}
      {modeConfig}
    />
  </div>
</div>

<style>
  .pattern-interrogator {
    display: flex;
    flex-direction: column;
    gap: var(--space-8);
  }

  .mystical-intro {
    text-align: center;
    padding: var(--space-6) 0;
  }

  .intro-text {
    font-size: var(--text-lg);
    color: var(--glow-violet);
    margin: 0 0 var(--space-2);
    letter-spacing: var(--tracking-wide);
    text-shadow: 0 0 12px var(--glow-violet);
  }

  .intro-hint {
    font-size: var(--text-sm);
    color: var(--text-muted);
    font-style: italic;
    margin: 0;
  }

  /* Pattern Constellation */
  .patterns-constellation {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
    gap: var(--space-4);
    padding: var(--space-4);
    background: radial-gradient(circle at center, var(--void-2) 0%, var(--void-1) 100%);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-lg);
  }

  .pattern-orb {
    aspect-ratio: 1;
    background: transparent;
    border: none;
    cursor: pointer;
    padding: 0;
    position: relative;
    animation: orb-float 3s ease-in-out infinite;
    animation-delay: var(--orb-delay);
  }

  @keyframes orb-float {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-8px); }
  }

  .orb-inner {
    width: 100%;
    height: 100%;
    background: linear-gradient(135deg, var(--void-3) 0%, var(--void-2) 100%);
    border: 2px solid var(--border-subtle);
    border-radius: 50%;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: var(--space-1);
    padding: var(--space-3);
    transition: all 0.4s var(--ease-water);
    transform: scale(var(--orb-size, 1));
  }

  .pattern-orb:hover .orb-inner {
    border-color: var(--glow-violet);
    background: linear-gradient(135deg, var(--void-4) 0%, var(--void-3) 100%);
    box-shadow: 0 0 20px rgba(157, 124, 216, 0.3);
  }

  .pattern-orb.selected .orb-inner {
    border-color: var(--glow-violet);
    background: linear-gradient(135deg, var(--void-4) 0%, var(--void-3) 100%);
    box-shadow: 
      0 0 30px var(--glow-violet),
      inset 0 0 20px rgba(157, 124, 216, 0.2);
  }

  .pattern-orb.glowing .orb-inner {
    animation: pulse-glow-orb 2s ease-in-out infinite;
  }

  @keyframes pulse-glow-orb {
    0%, 100% { box-shadow: 0 0 20px var(--glow-violet); }
    50% { box-shadow: 0 0 40px var(--glow-violet); }
  }

  .orb-symbol {
    font-size: var(--text-xl);
    color: var(--glow-violet);
    opacity: 0.6;
    transition: all 0.4s var(--ease-water);
  }

  .pattern-orb:hover .orb-symbol,
  .pattern-orb.selected .orb-symbol {
    opacity: 1;
    text-shadow: 0 0 12px var(--glow-violet);
  }

  .orb-name {
    font-size: var(--text-xs);
    color: var(--text-secondary);
    text-align: center;
    line-height: var(--leading-tight);
    font-weight: 500;
    transition: color 0.4s var(--ease-water);
  }

  .pattern-orb:hover .orb-name,
  .pattern-orb.selected .orb-name {
    color: var(--glow-violet);
  }

  .orb-count {
    font-family: var(--font-mono);
    font-size: var(--text-xs);
    color: var(--text-muted);
  }

  /* Pattern Revelation */
  .pattern-revelation {
    background: linear-gradient(135deg, var(--void-2) 0%, var(--void-3) 100%);
    border: 2px solid var(--glow-violet);
    border-radius: var(--radius-lg);
    padding: var(--space-6);
    box-shadow: 
      0 0 40px rgba(157, 124, 216, 0.2),
      inset 0 0 30px rgba(0, 0, 0, 0.3);
    animation: revelation-appear 0.6s var(--ease-water);
  }

  @keyframes revelation-appear {
    from {
      opacity: 0;
      transform: scale(0.95);
    }
    to {
      opacity: 1;
      transform: scale(1);
    }
  }

  .revelation-header {
    text-align: center;
    margin-bottom: var(--space-6);
    padding-bottom: var(--space-4);
    border-bottom: 1px solid var(--glow-violet);
  }

  .revelation-title {
    font-size: var(--text-2xl);
    font-weight: 500;
    color: var(--glow-violet);
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
    margin: 0 0 var(--space-3);
    text-shadow: 0 0 20px var(--glow-violet);
  }

  .revelation-meta {
    display: flex;
    justify-content: center;
    gap: var(--space-6);
    flex-wrap: wrap;
  }

  .meta-item {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    font-size: var(--text-sm);
    color: var(--text-secondary);
  }

  .meta-icon {
    color: var(--glow-violet);
    font-size: var(--text-base);
  }

  .revelation-controls {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: var(--space-4);
    flex-wrap: wrap;
  }

  .mystical-toggle {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    cursor: pointer;
  }

  .mystical-toggle input {
    display: none;
  }

  .toggle-label {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    padding: var(--space-2) var(--space-4);
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-full);
    font-size: var(--text-sm);
    color: var(--text-secondary);
    transition: all 0.3s var(--ease-water);
  }

  .mystical-toggle:hover .toggle-label {
    border-color: var(--glow-violet);
    color: var(--glow-violet);
  }

  .mystical-toggle input:checked + .toggle-label {
    border-color: var(--glow-violet);
    background: rgba(157, 124, 216, 0.1);
    color: var(--glow-violet);
  }

  .toggle-icon {
    font-size: var(--text-base);
  }

  .interrogate-btn {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    padding: var(--space-3) var(--space-6);
    background: linear-gradient(135deg, var(--glow-violet) 0%, rgba(157, 124, 216, 0.8) 100%);
    border: none;
    border-radius: var(--radius-full);
    color: var(--void-0);
    font-size: var(--text-sm);
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
    cursor: pointer;
    transition: all 0.3s var(--ease-water);
    box-shadow: 0 0 20px rgba(157, 124, 216, 0.4);
  }

  .interrogate-btn:hover:not(:disabled) {
    transform: translateY(-2px);
    box-shadow: 0 0 30px rgba(157, 124, 216, 0.6);
  }

  .interrogate-btn:disabled {
    opacity: 0.6;
    cursor: not-allowed;
  }

  .btn-icon {
    font-size: var(--text-base);
  }

  .btn-spinner {
    font-size: var(--text-base);
    animation: spin 1s linear infinite;
  }

  @keyframes spin {
    to { transform: rotate(360deg); }
  }

  .response-section {
    margin-top: var(--space-4);
  }

  /* Responsive */
  @media (max-width: 768px) {
    .patterns-constellation {
      grid-template-columns: repeat(auto-fill, minmax(100px, 1fr));
      gap: var(--space-3);
    }

    .revelation-title {
      font-size: var(--text-xl);
    }

    .revelation-controls {
      flex-direction: column;
      width: 100%;
    }

    .interrogate-btn {
      width: 100%;
      justify-content: center;
    }
  }
</style>
