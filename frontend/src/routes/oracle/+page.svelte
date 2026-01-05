<script lang="ts">
  import { onMount, onDestroy } from 'svelte';
  import {
    activeMode,
    oracleStats,
    oracleStatsLoading,
    oracleAvailable,
    fetchOracleStats,
    checkOracleStatus,
    setActiveMode,
    ORACLE_MODES,
    type OracleMode
  } from '$lib/stores/oracle';

  // Mode components
  import TemporalAnomalyHunter from '$lib/components/oracle/TemporalAnomalyHunter.svelte';
  import PatternInterrogator from '$lib/components/oracle/PatternInterrogator.svelte';
  import EntityTrajectoryMapper from '$lib/components/oracle/EntityTrajectoryMapper.svelte';
  import CompressionPointArchaeology from '$lib/components/oracle/CompressionPointArchaeology.svelte';
  import NutrientExtractionMaximizer from '$lib/components/oracle/NutrientExtractionMaximizer.svelte';
  import SynthesisReactor from '$lib/components/oracle/SynthesisReactor.svelte';
  import BehavioralOracle from '$lib/components/oracle/BehavioralOracle.svelte';

  let initializing = $state(true);
  let autoMode = $state(false);
  let autoInterval: ReturnType<typeof setInterval> | null = null;
  let hoveredCard: OracleMode | null = $state(null);
  let selectedCard: OracleMode | null = $state(null);

  onMount(async () => {
    await Promise.all([checkOracleStatus(), fetchOracleStats()]);
    initializing = false;
  });

  onDestroy(() => {
    if (autoInterval) {
      clearInterval(autoInterval);
    }
  });

  function handleCardSelect(mode: OracleMode) {
    selectedCard = mode;
    setActiveMode(mode);
    
    // Auto-dismiss selection after viewing
    setTimeout(() => {
      if (!autoMode) {
        selectedCard = null;
      }
    }, 15000);
  }

  function toggleAutoMode() {
    autoMode = !autoMode;
    
    if (autoMode) {
      // Cycle through modes automatically
      let currentIndex = 0;
      autoInterval = setInterval(() => {
        currentIndex = (currentIndex + 1) % ORACLE_MODES.length;
        handleCardSelect(ORACLE_MODES[currentIndex].id);
      }, 20000); // Change every 20 seconds
      
      // Start with first mode
      handleCardSelect(ORACLE_MODES[0].id);
    } else {
      if (autoInterval) {
        clearInterval(autoInterval);
        autoInterval = null;
      }
      selectedCard = null;
    }
  }

  // Stats summary
  let statsSummary = $derived(() => {
    if (!$oracleStats) return null;
    return {
      patterns: $oracleStats.patterns.length,
      people: $oracleStats.people.length,
      gaps: $oracleStats.temporal_gaps.length,
      clusters: $oracleStats.high_toxicity_clusters.length,
      compressed: $oracleStats.nutrient_compressed.length
    };
  });
</script>

<div class="oracle-page">
  {#if initializing || $oracleStatsLoading}
    <div class="loading-state">
      <div class="mystical-spinner">
        <div class="spinner-ring"></div>
        <div class="spinner-ring"></div>
        <div class="spinner-ring"></div>
      </div>
      <p class="loading-text">The Oracle awakens...</p>
      <p class="loading-hint">Channeling ancient patterns from the deep</p>
    </div>
  {:else}
    <header class="mystical-header">
      <div class="header-content">
        <h1 class="oracle-title">
          <span class="title-symbol">✦</span>
          Oracle
          <span class="title-symbol">✦</span>
        </h1>
        <p class="oracle-subtitle">Seven paths to hidden knowledge</p>
      </div>
      
      <div class="header-controls">
        <button 
          class="auto-mode-toggle"
          class:active={autoMode}
          onclick={toggleAutoMode}
        >
          <span class="toggle-icon">{autoMode ? '◉' : '○'}</span>
          <span class="toggle-text">Automatic Reading</span>
        </button>
        
        <div class="oracle-status">
          <span class="status-orb" class:online={$oracleAvailable}></span>
          <span class="status-text">{$oracleAvailable ? 'Oracle Online' : 'Oracle Dormant'}</span>
        </div>
      </div>
    </header>

    {#if !selectedCard}
      <!-- Tarot Card Spread -->
      <section class="card-spread">
        <p class="spread-instruction">Draw a card to receive your reading</p>
        
        <div class="cards-container">
          {#each ORACLE_MODES as mode, index}
            <button
              class="tarot-card"
              class:hovered={hoveredCard === mode.id}
              style="--card-color: {mode.color}; --card-delay: {index * 50}ms"
              onmouseenter={() => hoveredCard = mode.id}
              onmouseleave={() => hoveredCard = null}
              onclick={() => handleCardSelect(mode.id)}
            >
              <div class="card-inner">
                <div class="card-front">
                  <div class="card-border"></div>
                  <div class="card-symbol">{mode.icon}</div>
                  <div class="card-title">{mode.label}</div>
                  <div class="card-description">{mode.description}</div>
                  <div class="card-footer">
                    <span class="card-number">{String(index + 1).padStart(2, '0')}</span>
                    <span class="card-sigil">✦</span>
                  </div>
                </div>
              </div>
            </button>
          {/each}
        </div>

        {#if statsSummary()}
          <div class="mystical-stats">
            <div class="stat-rune">
              <span class="rune-symbol">◈</span>
              <span class="rune-value">{statsSummary()?.patterns}</span>
              <span class="rune-label">Patterns</span>
            </div>
            <div class="stat-rune">
              <span class="rune-symbol">◆</span>
              <span class="rune-value">{statsSummary()?.people}</span>
              <span class="rune-label">Entities</span>
            </div>
            <div class="stat-rune">
              <span class="rune-symbol">◇</span>
              <span class="rune-value">{statsSummary()?.gaps}</span>
              <span class="rune-label">Voids</span>
            </div>
            <div class="stat-rune">
              <span class="rune-symbol">◉</span>
              <span class="rune-value">{statsSummary()?.clusters}</span>
              <span class="rune-label">Clusters</span>
            </div>
            <div class="stat-rune">
              <span class="rune-symbol">✧</span>
              <span class="rune-value">{statsSummary()?.compressed}</span>
              <span class="rune-label">Insights</span>
            </div>
          </div>
        {/if}
      </section>
    {:else}
      <!-- Reading View -->
      <section class="reading-view">
        <button class="return-button" onclick={() => selectedCard = null}>
          <span class="return-icon">←</span>
          Return to the spread
        </button>

        {#if selectedCard}
          {@const modeConfig = ORACLE_MODES.find(m => m.id === selectedCard)}
          {#if modeConfig}
            <div class="reading-header">
              <div class="reading-card-display" style="--card-color: {modeConfig.color}">
                <div class="display-symbol">{modeConfig.icon}</div>
                <h2 class="display-title">{modeConfig.label}</h2>
                <p class="display-desc">{modeConfig.description}</p>
              </div>
            </div>
          {/if}
        {/if}

        <div class="reading-content">
          {#if $activeMode === 'temporal'}
            <TemporalAnomalyHunter />
          {:else if $activeMode === 'pattern'}
            <PatternInterrogator />
          {:else if $activeMode === 'entity'}
            <EntityTrajectoryMapper />
          {:else if $activeMode === 'compression'}
            <CompressionPointArchaeology />
          {:else if $activeMode === 'nutrient'}
            <NutrientExtractionMaximizer />
          {:else if $activeMode === 'synthesis'}
            <SynthesisReactor />
          {:else if $activeMode === 'behavioral'}
            <BehavioralOracle />
          {/if}
        </div>
      </section>
    {/if}
  {/if}
</div>

<style>
  .oracle-page {
    max-width: 1600px;
    margin: 0 auto;
    padding: var(--space-6) var(--space-4);
    min-height: 100vh;
  }

  /* ═══════════════════════════════════════════════════════════════════════════
     MYSTICAL HEADER
     ═══════════════════════════════════════════════════════════════════════════ */
  
  .mystical-header {
    text-align: center;
    margin-bottom: var(--space-12);
    padding-bottom: var(--space-8);
    border-bottom: 1px solid var(--border-subtle);
    position: relative;
  }

  .mystical-header::after {
    content: '';
    position: absolute;
    bottom: -1px;
    left: 50%;
    transform: translateX(-50%);
    width: 200px;
    height: 1px;
    background: linear-gradient(90deg, transparent, var(--glow-violet), transparent);
  }

  .header-content {
    margin-bottom: var(--space-6);
  }

  .oracle-title {
    font-size: var(--text-3xl);
    font-weight: 300;
    letter-spacing: var(--tracking-wide);
    color: var(--text-primary);
    margin: 0 0 var(--space-3);
    text-transform: uppercase;
  }

  .title-symbol {
    color: var(--glow-violet);
    font-size: var(--text-2xl);
    margin: 0 var(--space-4);
    animation: pulse-glow 3s ease-in-out infinite;
  }

  @keyframes pulse-glow {
    0%, 100% { opacity: 0.6; text-shadow: 0 0 8px var(--glow-violet); }
    50% { opacity: 1; text-shadow: 0 0 16px var(--glow-violet); }
  }

  .oracle-subtitle {
    font-size: var(--text-sm);
    color: var(--text-muted);
    font-style: italic;
    margin: 0;
    letter-spacing: var(--tracking-wide);
  }

  .header-controls {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: var(--space-6);
    flex-wrap: wrap;
  }

  .auto-mode-toggle {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    padding: var(--space-3) var(--space-6);
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-full);
    color: var(--text-secondary);
    font-size: var(--text-sm);
    cursor: pointer;
    transition: all var(--duration-normal) var(--ease-water);
  }

  .auto-mode-toggle:hover {
    border-color: var(--glow-violet);
    background: rgba(157, 124, 216, 0.05);
  }

  .auto-mode-toggle.active {
    border-color: var(--glow-violet);
    background: rgba(157, 124, 216, 0.15);
    color: var(--glow-violet);
    box-shadow: 0 0 20px rgba(157, 124, 216, 0.3);
  }

  .toggle-icon {
    font-size: var(--text-lg);
    animation: rotate-slow 20s linear infinite;
  }

  .auto-mode-toggle.active .toggle-icon {
    animation: rotate-slow 4s linear infinite;
  }

  @keyframes rotate-slow {
    from { transform: rotate(0deg); }
    to { transform: rotate(360deg); }
  }

  .oracle-status {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    font-size: var(--text-xs);
    color: var(--text-muted);
    font-family: var(--font-mono);
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
  }

  .status-orb {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--glow-coral);
    box-shadow: 0 0 8px var(--glow-coral);
    animation: pulse-orb 2s ease-in-out infinite;
  }

  .status-orb.online {
    background: var(--glow-teal);
    box-shadow: 0 0 8px var(--glow-teal);
  }

  @keyframes pulse-orb {
    0%, 100% { opacity: 0.6; }
    50% { opacity: 1; }
  }

  /* ═══════════════════════════════════════════════════════════════════════════
     LOADING STATE
     ═══════════════════════════════════════════════════════════════════════════ */
  
  .loading-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    min-height: 60vh;
    text-align: center;
  }

  .mystical-spinner {
    position: relative;
    width: 120px;
    height: 120px;
    margin-bottom: var(--space-8);
  }

  .spinner-ring {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    border: 2px solid transparent;
    border-top-color: var(--glow-violet);
    border-radius: 50%;
    animation: spin-mystical 3s linear infinite;
  }

  .spinner-ring:nth-child(1) {
    width: 80px;
    height: 80px;
    border-top-color: var(--glow-violet);
    animation-duration: 2s;
  }

  .spinner-ring:nth-child(2) {
    width: 100px;
    height: 100px;
    border-top-color: var(--glow-cyan);
    animation-duration: 3s;
    animation-direction: reverse;
  }

  .spinner-ring:nth-child(3) {
    width: 120px;
    height: 120px;
    border-top-color: var(--glow-amber);
    animation-duration: 4s;
  }

  @keyframes spin-mystical {
    to { transform: translate(-50%, -50%) rotate(360deg); }
  }

  .loading-text {
    font-size: var(--text-lg);
    color: var(--text-primary);
    margin: 0 0 var(--space-2);
    font-weight: 300;
    letter-spacing: var(--tracking-wide);
  }

  .loading-hint {
    font-size: var(--text-sm);
    color: var(--text-muted);
    font-style: italic;
    margin: 0;
  }

  /* ═══════════════════════════════════════════════════════════════════════════
     TAROT CARD SPREAD
     ═══════════════════════════════════════════════════════════════════════════ */
  
  .card-spread {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: var(--space-8);
  }

  .spread-instruction {
    font-size: var(--text-base);
    color: var(--text-secondary);
    font-style: italic;
    text-align: center;
    margin: 0;
    letter-spacing: var(--tracking-wide);
  }

  .cards-container {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: var(--space-6);
    width: 100%;
    max-width: 1400px;
    padding: var(--space-4);
  }

  .tarot-card {
    aspect-ratio: 2/3;
    background: transparent;
    border: none;
    cursor: pointer;
    perspective: 1000px;
    animation: card-entrance 0.6s var(--ease-water) backwards;
    animation-delay: var(--card-delay);
  }

  @keyframes card-entrance {
    from {
      opacity: 0;
      transform: translateY(30px) rotateX(-15deg);
    }
    to {
      opacity: 1;
      transform: translateY(0) rotateX(0);
    }
  }

  .card-inner {
    width: 100%;
    height: 100%;
    transition: transform 0.6s var(--ease-water);
    transform-style: preserve-3d;
  }

  .tarot-card:hover .card-inner {
    transform: translateY(-12px) rotateX(5deg);
  }

  .card-front {
    width: 100%;
    height: 100%;
    background: linear-gradient(135deg, var(--void-2) 0%, var(--void-3) 100%);
    border: 2px solid var(--border-subtle);
    border-radius: var(--radius-lg);
    padding: var(--space-6);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: space-between;
    position: relative;
    overflow: hidden;
    transition: all 0.4s var(--ease-water);
  }

  .tarot-card:hover .card-front {
    border-color: var(--card-color);
    box-shadow: 
      0 0 30px rgba(0, 0, 0, 0.5),
      0 0 60px var(--card-color),
      inset 0 0 20px rgba(0, 0, 0, 0.3);
  }

  .card-border {
    position: absolute;
    inset: 8px;
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    pointer-events: none;
    transition: border-color 0.4s var(--ease-water);
  }

  .tarot-card:hover .card-border {
    border-color: var(--card-color);
  }

  .card-symbol {
    font-family: var(--font-mono);
    font-size: var(--text-3xl);
    font-weight: 600;
    color: var(--text-muted);
    margin-top: var(--space-4);
    transition: all 0.4s var(--ease-water);
  }

  .tarot-card:hover .card-symbol {
    color: var(--card-color);
    text-shadow: 0 0 20px var(--card-color);
    transform: scale(1.1);
  }

  .card-title {
    font-size: var(--text-base);
    font-weight: 500;
    color: var(--text-primary);
    text-align: center;
    letter-spacing: var(--tracking-wide);
    text-transform: uppercase;
    margin: var(--space-4) 0;
    transition: color 0.4s var(--ease-water);
  }

  .tarot-card:hover .card-title {
    color: var(--card-color);
  }

  .card-description {
    font-size: var(--text-xs);
    color: var(--text-muted);
    text-align: center;
    line-height: var(--leading-relaxed);
    flex: 1;
    display: flex;
    align-items: center;
    font-style: italic;
  }

  .card-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    width: 100%;
    padding-top: var(--space-4);
    border-top: 1px solid var(--border-subtle);
    font-family: var(--font-mono);
    font-size: var(--text-xs);
    color: var(--text-muted);
    transition: all 0.4s var(--ease-water);
  }

  .tarot-card:hover .card-footer {
    border-top-color: var(--card-color);
    color: var(--card-color);
  }

  .card-sigil {
    font-size: var(--text-sm);
  }

  /* ═══════════════════════════════════════════════════════════════════════════
     MYSTICAL STATS
     ═══════════════════════════════════════════════════════════════════════════ */
  
  .mystical-stats {
    display: flex;
    justify-content: center;
    gap: var(--space-8);
    flex-wrap: wrap;
    padding: var(--space-8);
    margin-top: var(--space-6);
    border-top: 1px solid var(--border-subtle);
    width: 100%;
  }

  .stat-rune {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: var(--space-2);
  }

  .rune-symbol {
    font-size: var(--text-2xl);
    color: var(--glow-violet);
    text-shadow: 0 0 12px var(--glow-violet);
  }

  .rune-value {
    font-family: var(--font-mono);
    font-size: var(--text-xl);
    font-weight: 500;
    color: var(--text-primary);
  }

  .rune-label {
    font-size: var(--text-xs);
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
  }

  /* ═══════════════════════════════════════════════════════════════════════════
     READING VIEW
     ═══════════════════════════════════════════════════════════════════════════ */
  
  .reading-view {
    animation: fade-in 0.6s var(--ease-water);
  }

  @keyframes fade-in {
    from { opacity: 0; transform: translateY(20px); }
    to { opacity: 1; transform: translateY(0); }
  }

  .return-button {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    padding: var(--space-2) var(--space-4);
    background: transparent;
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-full);
    color: var(--text-secondary);
    font-size: var(--text-sm);
    cursor: pointer;
    margin-bottom: var(--space-6);
    transition: all var(--duration-fast) var(--ease-water);
  }

  .return-button:hover {
    border-color: var(--glow-violet);
    color: var(--glow-violet);
    background: rgba(157, 124, 216, 0.05);
  }

  .return-icon {
    font-size: var(--text-lg);
  }

  .reading-header {
    display: flex;
    justify-content: center;
    margin-bottom: var(--space-8);
  }

  .reading-card-display {
    background: linear-gradient(135deg, var(--void-2) 0%, var(--void-3) 100%);
    border: 2px solid var(--card-color);
    border-radius: var(--radius-lg);
    padding: var(--space-8);
    text-align: center;
    max-width: 400px;
    box-shadow: 
      0 0 40px rgba(0, 0, 0, 0.5),
      0 0 80px var(--card-color),
      inset 0 0 30px rgba(0, 0, 0, 0.3);
    position: relative;
  }

  .reading-card-display::before {
    content: '';
    position: absolute;
    inset: 8px;
    border: 1px solid var(--card-color);
    border-radius: var(--radius-md);
    opacity: 0.5;
  }

  .display-symbol {
    font-family: var(--font-mono);
    font-size: 4rem;
    font-weight: 600;
    color: var(--card-color);
    text-shadow: 0 0 30px var(--card-color);
    margin-bottom: var(--space-4);
  }

  .display-title {
    font-size: var(--text-2xl);
    font-weight: 500;
    color: var(--card-color);
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
    margin: 0 0 var(--space-3);
  }

  .display-desc {
    font-size: var(--text-sm);
    color: var(--text-secondary);
    font-style: italic;
    margin: 0;
    line-height: var(--leading-relaxed);
  }

  .reading-content {
    max-width: 1200px;
    margin: 0 auto;
  }

  /* ═══════════════════════════════════════════════════════════════════════════
     RESPONSIVE
     ═══════════════════════════════════════════════════════════════════════════ */
  
  @media (max-width: 1024px) {
    .cards-container {
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: var(--space-4);
    }

    .mystical-stats {
      gap: var(--space-6);
    }
  }

  @media (max-width: 640px) {
    .oracle-title {
      font-size: var(--text-2xl);
    }

    .title-symbol {
      font-size: var(--text-lg);
      margin: 0 var(--space-2);
    }

    .cards-container {
      grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
      gap: var(--space-3);
    }

    .card-front {
      padding: var(--space-4);
    }

    .card-symbol {
      font-size: var(--text-2xl);
    }

    .card-title {
      font-size: var(--text-sm);
    }

    .mystical-stats {
      gap: var(--space-4);
    }

    .rune-symbol {
      font-size: var(--text-xl);
    }

    .header-controls {
      flex-direction: column;
      gap: var(--space-3);
    }
  }
</style>
