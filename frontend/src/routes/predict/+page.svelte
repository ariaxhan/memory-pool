<script lang="ts">
  import { onMount } from 'svelte';
  import { api } from '$lib/api/client';
  import { matter, fetchMatter } from '$lib/stores/matter';

  let modelStatus = $state({ pool_health: { trained: false }, synthesis_type: { trained: false } });
  let isLoadingStatus = $state(true);
  let isTraining = $state(false);
  let trainingTarget = $state<'pool_health' | 'synthesis_type' | 'all'>('all');
  let trainingResult = $state<any>(null);
  let showAdvancedTraining = $state(false);

  // Advanced training options
  let nEstimators = $state(100);
  let testSize = $state(0.2);
  let randomState = $state(42);

  // Health prediction state
  let daysBack = $state(7);
  let healthPrediction = $state<any>(null);
  let isPredictingHealth = $state(false);

  // Synthesis prediction state
  let selectedMatterIds = $state<string[]>([]);
  let synthesisPrediction = $state<any>(null);
  let isPredictingSynthesis = $state(false);
  let matterSearchQuery = $state('');

  // UI state
  let activeSection = $state<'overview' | 'train' | 'predict-health' | 'predict-synthesis'>('overview');

  onMount(async () => {
    await fetchMatter({});
    await loadModelStatus();
  });

  async function loadModelStatus() {
    try {
      isLoadingStatus = true;
      modelStatus = await api.getModelStatus();
    } catch (error) {
      console.error('Failed to load model status:', error);
    } finally {
      isLoadingStatus = false;
    }
  }

  async function trainModels() {
    try {
      isTraining = true;
      trainingResult = null;
      const result = await api.trainModels(trainingTarget);
      trainingResult = result;
      await loadModelStatus();
    } catch (error: any) {
      trainingResult = { error: error.message };
    } finally {
      isTraining = false;
    }
  }

  async function predictHealth() {
    try {
      isPredictingHealth = true;
      healthPrediction = await api.predictHealth(daysBack);
    } catch (error: any) {
      healthPrediction = { error: error.message };
    } finally {
      isPredictingHealth = false;
    }
  }

  async function predictSynthesis() {
    if (selectedMatterIds.length === 0) {
      synthesisPrediction = { error: 'Please select at least one memory matter entry' };
      return;
    }

    try {
      isPredictingSynthesis = true;
      synthesisPrediction = await api.predictSynthesis(selectedMatterIds);
    } catch (error: any) {
      synthesisPrediction = { error: error.message };
    } finally {
      isPredictingSynthesis = false;
    }
  }

  function toggleMatterId(id: string) {
    if (selectedMatterIds.includes(id)) {
      selectedMatterIds = selectedMatterIds.filter(i => i !== id);
    } else {
      selectedMatterIds = [...selectedMatterIds, id];
    }
  }

  function clearSelectedMatter() {
    selectedMatterIds = [];
  }

  function getHealthColor(health: string) {
    const colors: Record<string, string> = {
      'thriving': '#10b981',
      'stressed': '#f59e0b',
      'traumatized': '#ef4444',
      'dissociated': '#6b7280'
    };
    return colors[health] || '#9ca3af';
  }

  function getSynthesisColor(type: string) {
    const colors: Record<string, string> = {
      'medicine': '#10b981',
      'material': '#3b82f6',
      'fuel': '#f59e0b',
      'toxin': '#ef4444',
      'unknown': '#6b7280'
    };
    return colors[type] || '#9ca3af';
  }

  const filteredMatter = $derived(
    matterSearchQuery
      ? $matter.filter(m =>
          m.id.toLowerCase().includes(matterSearchQuery.toLowerCase()) ||
          m.raw.toLowerCase().includes(matterSearchQuery.toLowerCase()) ||
          m.tags?.toLowerCase().includes(matterSearchQuery.toLowerCase())
        )
      : $matter
  );
</script>

<div class="predict-page">
  <header class="page-header">
    <div class="header-content">
      <h1>◬ Predictive Modeling</h1>
      <p class="subtitle">Use machine learning to predict future patterns from your past data</p>
    </div>
  </header>

  <!-- Navigation Tabs -->
  <nav class="section-nav">
    <button
      class="nav-tab"
      class:active={activeSection === 'overview'}
      onclick={() => activeSection = 'overview'}
    >
      <span class="tab-icon">◎</span>
      <span class="tab-label">Overview</span>
    </button>
    <button
      class="nav-tab"
      class:active={activeSection === 'train'}
      onclick={() => activeSection = 'train'}
    >
      <span class="tab-icon">◆</span>
      <span class="tab-label">Train Models</span>
    </button>
    <button
      class="nav-tab"
      class:active={activeSection === 'predict-health'}
      onclick={() => activeSection = 'predict-health'}
      disabled={!modelStatus.pool_health.trained}
    >
      <span class="tab-icon">◇</span>
      <span class="tab-label">Predict Health</span>
    </button>
    <button
      class="nav-tab"
      class:active={activeSection === 'predict-synthesis'}
      onclick={() => activeSection = 'predict-synthesis'}
      disabled={!modelStatus.synthesis_type.trained}
    >
      <span class="tab-icon">◈</span>
      <span class="tab-label">Predict Synthesis</span>
    </button>
  </nav>

  <!-- Overview Section -->
  {#if activeSection === 'overview'}
    <div class="section-content animate-fade-in">
      <section class="info-card">
        <h2>What This Does</h2>
        <p class="lead">
          Transform your historical memory data into predictive insights about your future patterns, behaviors, and outcomes.
        </p>
        <p>
          This system uses <strong>Random Forest machine learning models</strong> to analyze patterns in your past
          experiences and calculate probabilities for future events. Think of it as learning from your history to
          anticipate what might come next.
        </p>
      </section>

      <section class="info-card">
        <h2>The Two Prediction Models</h2>

        <div class="model-explanation">
          <h3>1. Pool Health Predictor</h3>
          <div class="model-details">
            <p><strong>What it predicts:</strong> Your mental/emotional state in the coming week</p>
            <p><strong>How it works:</strong></p>
            <ul>
              <li>Analyzes weekly patterns in your memory data (toxicity, nutrient density, volume)</li>
              <li>Learns correlations between memory patterns and recorded pool health states</li>
              <li>Predicts future health: <span style="color: {getHealthColor('thriving')}">Thriving</span>,
                <span style="color: {getHealthColor('stressed')}">Stressed</span>,
                <span style="color: {getHealthColor('traumatized')}">Traumatized</span>, or
                <span style="color: {getHealthColor('dissociated')}">Dissociated</span></li>
            </ul>
            <p><strong>Use case:</strong> "Based on my recent memory patterns, how am I likely to feel next week?"</p>
            <p class="note">Requires: Multiple pool state snapshots over time (run <code>pool.py observe</code> regularly)</p>
          </div>
        </div>

        <div class="model-explanation">
          <h3>2. Synthesis Type Predictor</h3>
          <div class="model-details">
            <p><strong>What it predicts:</strong> What type of insight will emerge when you combine specific memories</p>
            <p><strong>How it works:</strong></p>
            <ul>
              <li>Studies past synthesis outputs and their source memories</li>
              <li>Learns which memory combinations (toxicity, layers, nutrients) produce which synthesis types</li>
              <li>Predicts synthesis type: <span style="color: {getSynthesisColor('medicine')}">Medicine</span>,
                <span style="color: {getSynthesisColor('material')}">Material</span>,
                <span style="color: {getSynthesisColor('fuel')}">Fuel</span>, or
                <span style="color: {getSynthesisColor('toxin')}">Toxin</span></li>
            </ul>
            <p><strong>Use case:</strong> "If I process these 3 memories together, what kind of insight am I likely to produce?"</p>
            <p class="note">Currently trained on {trainingResult?.results?.synthesis_type?.samples || '...'} synthesis outputs</p>
          </div>
        </div>
      </section>

      <section class="info-card">
        <h2>The Process</h2>
        <div class="process-flow">
          <div class="process-step">
            <div class="step-number">1</div>
            <div class="step-content">
              <h4>Collect Historical Data</h4>
              <p>Your memory matter entries, synthesis outputs, and pool states</p>
            </div>
          </div>
          <div class="process-arrow">→</div>
          <div class="process-step">
            <div class="step-number">2</div>
            <div class="step-content">
              <h4>Train Models</h4>
              <p>ML algorithms learn patterns and correlations from your data</p>
            </div>
          </div>
          <div class="process-arrow">→</div>
          <div class="process-step">
            <div class="step-number">3</div>
            <div class="step-content">
              <h4>Make Predictions</h4>
              <p>Apply learned patterns to predict future outcomes</p>
            </div>
          </div>
          <div class="process-arrow">→</div>
          <div class="process-step">
            <div class="step-number">4</div>
            <div class="step-content">
              <h4>Use Insights</h4>
              <p>Make informed decisions based on probability calculations</p>
            </div>
          </div>
        </div>
      </section>

      <section class="info-card">
        <h2>Model Status</h2>
        {#if isLoadingStatus}
          <p class="loading-text">Loading model status...</p>
        {:else}
          <div class="status-grid">
            <div class="status-card" class:trained={modelStatus.pool_health.trained}>
              <div class="status-icon">{modelStatus.pool_health.trained ? '✓' : '○'}</div>
              <h3>Pool Health Model</h3>
              <div class="status-text">
                {modelStatus.pool_health.trained ? 'Ready to predict' : 'Needs training'}
              </div>
              {#if !modelStatus.pool_health.trained}
                <p class="status-hint">Requires 5+ weekly pool state snapshots</p>
              {/if}
            </div>
            <div class="status-card" class:trained={modelStatus.synthesis_type.trained}>
              <div class="status-icon">{modelStatus.synthesis_type.trained ? '✓' : '○'}</div>
              <h3>Synthesis Type Model</h3>
              <div class="status-text">
                {modelStatus.synthesis_type.trained ? 'Ready to predict' : 'Needs training'}
              </div>
              {#if !modelStatus.synthesis_type.trained}
                <p class="status-hint">Requires 5+ synthesis outputs</p>
              {/if}
            </div>
          </div>
        {/if}
      </section>

      <div class="cta-section">
        <button class="btn-primary btn-large" onclick={() => activeSection = 'train'}>
          <span class="btn-icon">◆</span>
          Start Training Models
        </button>
      </div>
    </div>
  {/if}

  <!-- Training Section -->
  {#if activeSection === 'train'}
    <div class="section-content animate-fade-in">
      <section class="info-card">
        <h2>Train Prediction Models</h2>
        <p class="lead">
          Training teaches the machine learning models to recognize patterns in your historical data.
          The more quality data you have, the more accurate your predictions will be.
        </p>

        <div class="training-info">
          <h3>What Happens During Training:</h3>
          <ul>
            <li><strong>Data Aggregation:</strong> Your memories are grouped by time period and analyzed for patterns</li>
            <li><strong>Feature Extraction:</strong> Key metrics (toxicity, nutrients, layers) are calculated</li>
            <li><strong>Pattern Learning:</strong> The algorithm identifies correlations between features and outcomes</li>
            <li><strong>Model Validation:</strong> The model is tested on held-out data to measure accuracy</li>
            <li><strong>Model Storage:</strong> Trained models are saved for future predictions</li>
          </ul>
        </div>
      </section>

      <section class="control-card">
        <h3>Training Configuration</h3>

        <div class="form-grid">
          <div class="form-group">
            <label for="target" class="form-label">
              <span class="label-text">Target Model</span>
              <span class="label-hint">Which model(s) to train</span>
            </label>
            <select id="target" class="form-select" bind:value={trainingTarget} disabled={isTraining}>
              <option value="all">All Models (Recommended)</option>
              <option value="pool_health">Pool Health Only</option>
              <option value="synthesis_type">Synthesis Type Only</option>
            </select>
          </div>
        </div>

        <div class="advanced-toggle">
          <button class="toggle-btn" onclick={() => showAdvancedTraining = !showAdvancedTraining}>
            <span class="toggle-icon">{showAdvancedTraining ? '▼' : '▶'}</span>
            Advanced Options
          </button>
        </div>

        {#if showAdvancedTraining}
          <div class="advanced-options animate-fade-in">
            <div class="form-grid">
              <div class="form-group">
                <label for="n-estimators" class="form-label">
                  <span class="label-text">Number of Trees</span>
                  <span class="label-hint">More trees = more accurate but slower (50-200 recommended)</span>
                </label>
                <input
                  id="n-estimators"
                  type="number"
                  class="form-input"
                  bind:value={nEstimators}
                  min="10"
                  max="500"
                  step="10"
                  disabled={isTraining}
                />
              </div>

              <div class="form-group">
                <label for="test-size" class="form-label">
                  <span class="label-text">Test Split Ratio</span>
                  <span class="label-hint">% of data reserved for validation (0.1-0.3)</span>
                </label>
                <input
                  id="test-size"
                  type="number"
                  class="form-input"
                  bind:value={testSize}
                  min="0.1"
                  max="0.4"
                  step="0.05"
                  disabled={isTraining}
                />
              </div>

              <div class="form-group">
                <label for="random-state" class="form-label">
                  <span class="label-text">Random Seed</span>
                  <span class="label-hint">For reproducible results</span>
                </label>
                <input
                  id="random-state"
                  type="number"
                  class="form-input"
                  bind:value={randomState}
                  min="0"
                  max="999"
                  disabled={isTraining}
                />
              </div>
            </div>
          </div>
        {/if}

        <div class="action-row">
          <button class="btn-primary btn-large" onclick={trainModels} disabled={isTraining}>
            {#if isTraining}
              <span class="spinner"></span>
              Training Models...
            {:else}
              <span class="btn-icon">→</span>
              Train Models
            {/if}
          </button>
        </div>

        {#if trainingResult}
          <div class="result-panel" class:error={trainingResult.error}>
            {#if trainingResult.error}
              <div class="result-header error">
                <span class="result-icon">✗</span>
                <h4>Training Failed</h4>
              </div>
              <p class="error-message">{trainingResult.error}</p>
            {:else}
              <div class="result-header success">
                <span class="result-icon">✓</span>
                <h4>Training Complete</h4>
              </div>

              {#if trainingResult.results?.pool_health}
                <div class="result-section">
                  <h5>Pool Health Model</h5>
                  {#if trainingResult.results.pool_health.success}
                    <div class="metrics-grid">
                      <div class="metric">
                        <span class="metric-label">Training Samples</span>
                        <span class="metric-value">{trainingResult.results.pool_health.samples}</span>
                      </div>
                      {#if trainingResult.results.pool_health.accuracy}
                        <div class="metric">
                          <span class="metric-label">Accuracy</span>
                          <span class="metric-value">{(trainingResult.results.pool_health.accuracy * 100).toFixed(1)}%</span>
                        </div>
                      {/if}
                    </div>
                    <p class="result-note">✓ Model ready for predictions</p>
                  {:else}
                    <p class="error-message">{trainingResult.results.pool_health.error}</p>
                  {/if}
                </div>
              {/if}

              {#if trainingResult.results?.synthesis_type}
                <div class="result-section">
                  <h5>Synthesis Type Model</h5>
                  {#if trainingResult.results.synthesis_type.success}
                    <div class="metrics-grid">
                      <div class="metric">
                        <span class="metric-label">Training Samples</span>
                        <span class="metric-value">{trainingResult.results.synthesis_type.samples}</span>
                      </div>
                      {#if trainingResult.results.synthesis_type.accuracy}
                        <div class="metric">
                          <span class="metric-label">Accuracy</span>
                          <span class="metric-value">{(trainingResult.results.synthesis_type.accuracy * 100).toFixed(1)}%</span>
                        </div>
                      {/if}
                    </div>
                    <p class="result-note">✓ Model ready for predictions</p>
                  {:else}
                    <p class="error-message">{trainingResult.results.synthesis_type.error}</p>
                  {/if}
                </div>
              {/if}

              <div class="next-steps">
                <p class="next-steps-header">Next Steps:</p>
                <button class="btn-secondary" onclick={() => activeSection = 'predict-health'} disabled={!modelStatus.pool_health.trained}>
                  Predict Pool Health
                </button>
                <button class="btn-secondary" onclick={() => activeSection = 'predict-synthesis'} disabled={!modelStatus.synthesis_type.trained}>
                  Predict Synthesis Type
                </button>
              </div>
            {/if}
          </div>
        {/if}
      </section>
    </div>
  {/if}

  <!-- Health Prediction Section -->
  {#if activeSection === 'predict-health'}
    <div class="section-content animate-fade-in">
      <section class="info-card">
        <h2>Predict Pool Health</h2>
        <p class="lead">
          Based on your recent memory patterns, calculate the probability of different emotional/mental states in the coming week.
        </p>

        <div class="prediction-explanation">
          <h3>How This Prediction Works:</h3>
          <ol>
            <li><strong>Recent Memory Analysis:</strong> Examines memories from the past N days</li>
            <li><strong>Feature Calculation:</strong> Computes toxicity averages, nutrient levels, and memory volume</li>
            <li><strong>Pattern Matching:</strong> Compares current patterns to historical training data</li>
            <li><strong>Probability Calculation:</strong> Generates likelihood scores for each health state</li>
          </ol>
          <p class="insight">
            <strong>Insight:</strong> This helps you anticipate challenging periods and prepare appropriate support systems.
          </p>
        </div>
      </section>

      <section class="control-card">
        <h3>Prediction Configuration</h3>

        <div class="form-grid">
          <div class="form-group">
            <label for="days-back" class="form-label">
              <span class="label-text">Analysis Window</span>
              <span class="label-hint">How many days of recent memories to analyze (3-30 recommended)</span>
            </label>
            <div class="input-with-unit">
              <input
                id="days-back"
                type="number"
                class="form-input"
                bind:value={daysBack}
                min="1"
                max="365"
                disabled={isPredictingHealth}
              />
              <span class="input-unit">days</span>
            </div>
          </div>
        </div>

        <div class="action-row">
          <button
            class="btn-primary btn-large"
            onclick={predictHealth}
            disabled={isPredictingHealth || !modelStatus.pool_health.trained}
          >
            {#if isPredictingHealth}
              <span class="spinner"></span>
              Calculating...
            {:else}
              <span class="btn-icon">◇</span>
              Calculate Health Probability
            {/if}
          </button>
        </div>

        {#if healthPrediction}
          <div class="result-panel" class:error={healthPrediction.error}>
            {#if healthPrediction.error}
              <div class="result-header error">
                <span class="result-icon">✗</span>
                <h4>Prediction Failed</h4>
              </div>
              <p class="error-message">{healthPrediction.error}</p>
            {:else}
              <div class="prediction-result">
                <div class="result-header success">
                  <span class="result-icon">◆</span>
                  <h4>Health Prediction</h4>
                </div>

                <div class="main-prediction">
                  <p class="prediction-label">Most Likely State:</p>
                  <h3 class="prediction-value" style="color: {getHealthColor(healthPrediction.prediction)}">
                    {healthPrediction.prediction.toUpperCase()}
                  </h3>
                  <p class="confidence-text">
                    Confidence: <strong>{(healthPrediction.confidence * 100).toFixed(1)}%</strong>
                  </p>
                  <p class="analysis-summary">
                    Based on {healthPrediction.memory_count} memories from the past {healthPrediction.days_analyzed} days
                  </p>
                </div>

                <div class="probabilities-section">
                  <h5>Probability Distribution:</h5>
                  <div class="probability-bars">
                    {#each Object.entries(healthPrediction.probabilities).sort((a: any, b: any) => b[1] - a[1]) as [health, prob]}
                      <div class="prob-row">
                        <span class="prob-label">{health}</span>
                        <div class="prob-track">
                          <div
                            class="prob-fill"
                            style="width: {Number(prob) * 100}%; background: {getHealthColor(health)}"
                          ></div>
                          <span class="prob-value">{(Number(prob) * 100).toFixed(1)}%</span>
                        </div>
                      </div>
                    {/each}
                  </div>
                </div>

                <details class="features-details">
                  <summary>View Feature Analysis</summary>
                  <div class="features-grid">
                    {#each Object.entries(healthPrediction.features) as [feat, val]}
                      <div class="feature-card">
                        <span class="feature-name">{feat.replace(/_/g, ' ')}</span>
                        <span class="feature-val">{typeof val === 'number' ? val.toFixed(2) : val}</span>
                      </div>
                    {/each}
                  </div>
                </details>
              </div>
            {/if}
          </div>
        {/if}
      </section>
    </div>
  {/if}

  <!-- Synthesis Prediction Section -->
  {#if activeSection === 'predict-synthesis'}
    <div class="section-content animate-fade-in">
      <section class="info-card">
        <h2>Predict Synthesis Type</h2>
        <p class="lead">
          Select memories and calculate the probability of what type of synthesis (insight/pattern) will emerge when you process them together.
        </p>

        <div class="prediction-explanation">
          <h3>How This Prediction Works:</h3>
          <ol>
            <li><strong>Memory Selection:</strong> Choose 2+ memories you're considering synthesizing</li>
            <li><strong>Feature Extraction:</strong> Analyzes combined toxicity, nutrients, and layer presence</li>
            <li><strong>Pattern Matching:</strong> Compares to past synthesis outputs with similar characteristics</li>
            <li><strong>Type Prediction:</strong> Calculates probability for each synthesis type</li>
          </ol>
          <p class="insight">
            <strong>Insight:</strong> This helps you understand what kind of output to expect before investing energy in synthesis.
          </p>
        </div>
      </section>

      <section class="control-card">
        <h3>Memory Selection</h3>

        <div class="selection-header">
          <p class="selection-count">
            <strong>{selectedMatterIds.length}</strong> memories selected
          </p>
          {#if selectedMatterIds.length > 0}
            <button class="btn-text" onclick={clearSelectedMatter}>Clear All</button>
          {/if}
        </div>

        <div class="form-group">
          <label for="matter-search" class="form-label">
            <span class="label-text">Search Memories</span>
            <span class="label-hint">Filter by ID, content, or tags</span>
          </label>
          <input
            id="matter-search"
            type="text"
            class="form-input search-input"
            bind:value={matterSearchQuery}
            placeholder="Search memories..."
          />
        </div>

        <div class="matter-selector">
          <div class="matter-list">
            {#each filteredMatter.slice(0, 50) as entry}
              <label class="matter-item" class:selected={selectedMatterIds.includes(entry.id)}>
                <input
                  type="checkbox"
                  class="matter-checkbox"
                  checked={selectedMatterIds.includes(entry.id)}
                  onchange={() => toggleMatterId(entry.id)}
                />
                <div class="matter-content">
                  <div class="matter-header">
                    <span class="matter-id">{entry.id}</span>
                    <span class="matter-date">{entry.timestamp_actual}</span>
                  </div>
                  <div class="matter-metrics">
                    <span class="metric-badge toxicity">T: {entry.toxicity}</span>
                    <span class="metric-badge nutrient">N: {entry.nutrient_density}</span>
                    <span class="metric-badge layers">{entry.layers?.split('|').length || 0} layers</span>
                  </div>
                  <p class="matter-text">{entry.raw.slice(0, 100)}{entry.raw.length > 100 ? '...' : ''}</p>
                </div>
              </label>
            {/each}
          </div>
        </div>

        <div class="action-row">
          <button
            class="btn-primary btn-large"
            onclick={predictSynthesis}
            disabled={isPredictingSynthesis || selectedMatterIds.length === 0 || !modelStatus.synthesis_type.trained}
          >
            {#if isPredictingSynthesis}
              <span class="spinner"></span>
              Calculating...
            {:else}
              <span class="btn-icon">◈</span>
              Calculate Synthesis Probability
            {/if}
          </button>
        </div>

        {#if synthesisPrediction}
          <div class="result-panel" class:error={synthesisPrediction.error}>
            {#if synthesisPrediction.error}
              <div class="result-header error">
                <span class="result-icon">✗</span>
                <h4>Prediction Failed</h4>
              </div>
              <p class="error-message">{synthesisPrediction.error}</p>
            {:else}
              <div class="prediction-result">
                <div class="result-header success">
                  <span class="result-icon">◆</span>
                  <h4>Synthesis Prediction</h4>
                </div>

                <div class="main-prediction">
                  <p class="prediction-label">Most Likely Type:</p>
                  <h3 class="prediction-value" style="color: {getSynthesisColor(synthesisPrediction.prediction)}">
                    {synthesisPrediction.prediction.toUpperCase()}
                  </h3>
                  <p class="confidence-text">
                    Confidence: <strong>{(synthesisPrediction.confidence * 100).toFixed(1)}%</strong>
                  </p>
                  <p class="analysis-summary">
                    Based on {synthesisPrediction.found_ids.length} selected memories
                  </p>
                </div>

                <div class="probabilities-section">
                  <h5>Probability Distribution:</h5>
                  <div class="probability-bars">
                    {#each Object.entries(synthesisPrediction.probabilities).sort((a: any, b: any) => b[1] - a[1]) as [type, prob]}
                      <div class="prob-row">
                        <span class="prob-label">{type}</span>
                        <div class="prob-track">
                          <div
                            class="prob-fill"
                            style="width: {Number(prob) * 100}%; background: {getSynthesisColor(type)}"
                          ></div>
                          <span class="prob-value">{(Number(prob) * 100).toFixed(1)}%</span>
                        </div>
                      </div>
                    {/each}
                  </div>
                </div>

                <details class="features-details">
                  <summary>View Feature Analysis</summary>
                  <div class="features-grid">
                    {#each Object.entries(synthesisPrediction.features) as [feat, val]}
                      <div class="feature-card">
                        <span class="feature-name">{feat.replace(/_/g, ' ')}</span>
                        <span class="feature-val">{typeof val === 'number' ? val.toFixed(2) : val}</span>
                      </div>
                    {/each}
                  </div>
                </details>
              </div>
            {/if}
          </div>
        {/if}
      </section>
    </div>
  {/if}
</div>

<style>
  /* Base Layout */
  .predict-page {
    max-width: 1400px;
    margin: 0 auto;
    padding: 0;
  }

  .page-header {
    background: linear-gradient(135deg, var(--void-1) 0%, var(--void-2) 100%);
    border-bottom: 1px solid var(--border-visible);
    padding: 3rem 2rem 2rem;
    margin-bottom: 0;
  }

  .header-content {
    max-width: 1200px;
    margin: 0 auto;
  }

  .page-header h1 {
    font-size: 2.5rem;
    margin-bottom: 0.75rem;
    color: var(--text-primary);
  }

  .subtitle {
    font-size: 1.125rem;
    color: var(--text-secondary);
    margin: 0;
  }

  /* Navigation Tabs */
  .section-nav {
    display: flex;
    gap: 0;
    background: var(--void-1);
    border-bottom: 2px solid var(--border-visible);
    padding: 0 2rem;
    position: sticky;
    top: 0;
    z-index: 10;
  }

  .nav-tab {
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 0.5rem;
    padding: 1rem 1.5rem;
    background: transparent;
    border: none;
    border-bottom: 3px solid transparent;
    color: var(--text-secondary);
    font-size: 0.95rem;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.2s ease;
    white-space: nowrap;
  }

  .nav-tab:hover:not(:disabled) {
    color: var(--text-primary);
    background: var(--surface-1);
  }

  .nav-tab.active {
    color: var(--glow-cyan);
    border-bottom-color: var(--glow-cyan);
    background: var(--surface-1);
  }

  .nav-tab:disabled {
    opacity: 0.4;
    cursor: not-allowed;
  }

  .tab-icon {
    font-size: 1.25rem;
  }

  .tab-label {
    display: none;
  }

  @media (min-width: 768px) {
    .tab-label {
      display: inline;
    }
  }

  /* Section Content */
  .section-content {
    padding: 2rem;
    max-width: 1200px;
    margin: 0 auto;
  }

  /* Cards */
  .info-card,
  .control-card {
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    padding: 2rem;
    margin-bottom: 2rem;
  }

  .info-card h2,
  .control-card h3 {
    margin-top: 0;
    margin-bottom: 1rem;
    color: var(--text-primary);
  }

  .lead {
    font-size: 1.125rem;
    line-height: 1.6;
    color: var(--text-secondary);
    margin-bottom: 1.5rem;
  }

  .note {
    background: var(--surface-2);
    border-left: 3px solid var(--glow-cyan);
    padding: 0.75rem 1rem;
    margin-top: 1rem;
    border-radius: 4px;
    font-size: 0.9rem;
  }

  .note code {
    background: var(--void-2);
    padding: 0.2rem 0.4rem;
    border-radius: 3px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.85rem;
  }

  /* Model Explanations */
  .model-explanation {
    margin-bottom: 2rem;
  }

  .model-explanation h3 {
    color: var(--glow-cyan);
    margin-bottom: 1rem;
  }

  .model-details {
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-radius: 8px;
    padding: 1.5rem;
  }

  .model-details p {
    margin-bottom: 1rem;
  }

  .model-details ul {
    margin: 1rem 0;
    padding-left: 1.5rem;
  }

  .model-details li {
    margin-bottom: 0.5rem;
    color: var(--text-secondary);
  }

  /* Process Flow */
  .process-flow {
    display: flex;
    align-items: center;
    gap: 1rem;
    margin-top: 1.5rem;
    flex-wrap: wrap;
  }

  .process-step {
    flex: 1;
    min-width: 180px;
    display: flex;
    align-items: flex-start;
    gap: 1rem;
  }

  .step-number {
    width: 40px;
    height: 40px;
    border-radius: 50%;
    background: var(--glow-cyan);
    color: var(--void-1);
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 600;
    flex-shrink: 0;
  }

  .step-content h4 {
    margin: 0 0 0.5rem 0;
    color: var(--text-primary);
  }

  .step-content p {
    margin: 0;
    font-size: 0.9rem;
    color: var(--text-muted);
  }

  .process-arrow {
    color: var(--text-muted);
    font-size: 1.5rem;
    flex-shrink: 0;
  }

  /* Status Grid */
  .status-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
    gap: 1.5rem;
    margin-top: 1.5rem;
  }

  .status-card {
    background: var(--void-2);
    border: 2px solid var(--border-subtle);
    border-radius: 8px;
    padding: 1.5rem;
    text-align: center;
    transition: all 0.2s ease;
  }

  .status-card.trained {
    border-color: #10b981;
    background: linear-gradient(135deg, var(--void-2) 0%, rgba(16, 185, 129, 0.1) 100%);
  }

  .status-icon {
    font-size: 2.5rem;
    margin-bottom: 1rem;
  }

  .status-card h3 {
    margin: 0.5rem 0;
    font-size: 1.25rem;
  }

  .status-text {
    font-size: 1rem;
    font-weight: 600;
    color: var(--text-primary);
    margin-bottom: 0.5rem;
  }

  .status-hint {
    font-size: 0.85rem;
    color: var(--text-muted);
    margin: 0;
  }

  /* Forms */
  .form-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
    gap: 1.5rem;
    margin-bottom: 1.5rem;
  }

  .form-group {
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
  }

  .form-label {
    display: flex;
    flex-direction: column;
    gap: 0.25rem;
  }

  .label-text {
    font-weight: 600;
    color: var(--text-primary);
    font-size: 0.95rem;
  }

  .label-hint {
    font-size: 0.85rem;
    color: var(--text-muted);
  }

  .form-select,
  .form-input {
    padding: 0.75rem 1rem;
    background: var(--void-2);
    border: 1px solid var(--border-visible);
    border-radius: 6px;
    color: var(--text-primary);
    font-size: 1rem;
    font-family: inherit;
    transition: all 0.2s ease;
  }

  .form-select:hover,
  .form-input:hover {
    border-color: var(--glow-cyan);
  }

  .form-select:focus,
  .form-input:focus {
    outline: none;
    border-color: var(--glow-cyan);
    box-shadow: 0 0 0 3px rgba(6, 182, 212, 0.1);
  }

  .form-select:disabled,
  .form-input:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  .input-with-unit {
    display: flex;
    align-items: center;
    gap: 0.5rem;
  }

  .input-with-unit .form-input {
    flex: 1;
  }

  .input-unit {
    color: var(--text-muted);
    font-size: 0.9rem;
  }

  .search-input {
    background: var(--void-1);
  }

  /* Buttons */
  .btn-primary,
  .btn-secondary,
  .btn-text {
    padding: 0.75rem 1.5rem;
    border: none;
    border-radius: 6px;
    font-size: 1rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.2s ease;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 0.5rem;
  }

  .btn-primary {
    background: var(--glow-cyan);
    color: var(--void-1);
  }

  .btn-primary:hover:not(:disabled) {
    background: #0891b2;
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(6, 182, 212, 0.3);
  }

  .btn-secondary {
    background: var(--surface-2);
    color: var(--text-primary);
    border: 1px solid var(--border-visible);
  }

  .btn-secondary:hover:not(:disabled) {
    background: var(--surface-3);
    border-color: var(--glow-cyan);
  }

  .btn-text {
    background: transparent;
    color: var(--glow-cyan);
    padding: 0.5rem 1rem;
  }

  .btn-text:hover {
    background: rgba(6, 182, 212, 0.1);
  }

  .btn-large {
    padding: 1rem 2rem;
    font-size: 1.125rem;
  }

  .btn-primary:disabled,
  .btn-secondary:disabled {
    opacity: 0.5;
    cursor: not-allowed;
    transform: none;
  }

  .btn-icon {
    font-size: 1.25rem;
  }

  .spinner {
    width: 20px;
    height: 20px;
    border: 3px solid rgba(255, 255, 255, 0.3);
    border-top-color: white;
    border-radius: 50%;
    animation: spin 0.8s linear infinite;
  }

  @keyframes spin {
    to { transform: rotate(360deg); }
  }

  /* Advanced Options */
  .advanced-toggle {
    margin: 1rem 0;
  }

  .toggle-btn {
    background: transparent;
    border: 1px solid var(--border-subtle);
    color: var(--text-secondary);
    padding: 0.5rem 1rem;
    border-radius: 6px;
    cursor: pointer;
    font-size: 0.9rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
    transition: all 0.2s ease;
  }

  .toggle-btn:hover {
    background: var(--surface-2);
    color: var(--text-primary);
    border-color: var(--border-visible);
  }

  .toggle-icon {
    font-size: 0.75rem;
  }

  .advanced-options {
    margin-top: 1.5rem;
    padding-top: 1.5rem;
    border-top: 1px solid var(--border-subtle);
  }

  /* Action Row */
  .action-row {
    display: flex;
    gap: 1rem;
    margin-top: 1.5rem;
    flex-wrap: wrap;
  }

  /* Result Panel */
  .result-panel {
    margin-top: 2rem;
    background: var(--void-2);
    border: 1px solid var(--border-visible);
    border-radius: 8px;
    padding: 1.5rem;
  }

  .result-panel.error {
    border-color: #ef4444;
    background: rgba(239, 68, 68, 0.1);
  }

  .result-header {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    margin-bottom: 1.5rem;
  }

  .result-header h4 {
    margin: 0;
    font-size: 1.25rem;
  }

  .result-icon {
    font-size: 1.5rem;
  }

  .error-message {
    color: #ef4444;
    margin: 0;
  }

  .result-section {
    margin-bottom: 1.5rem;
    padding-bottom: 1.5rem;
    border-bottom: 1px solid var(--border-subtle);
  }

  .result-section:last-child {
    border-bottom: none;
    margin-bottom: 0;
    padding-bottom: 0;
  }

  .result-section h5 {
    margin-top: 0;
    margin-bottom: 1rem;
    color: var(--text-primary);
  }

  .metrics-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: 1rem;
    margin-bottom: 1rem;
  }

  .metric {
    background: var(--surface-1);
    padding: 1rem;
    border-radius: 6px;
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
  }

  .metric-label {
    font-size: 0.85rem;
    color: var(--text-muted);
  }

  .metric-value {
    font-size: 1.5rem;
    font-weight: 600;
    color: var(--glow-cyan);
  }

  .result-note {
    color: #10b981;
    margin: 0;
    font-size: 0.9rem;
  }

  .next-steps {
    margin-top: 1.5rem;
    padding-top: 1.5rem;
    border-top: 1px solid var(--border-subtle);
  }

  .next-steps-header {
    font-weight: 600;
    margin-bottom: 1rem;
  }

  .next-steps button {
    margin-right: 1rem;
    margin-bottom: 0.5rem;
  }

  /* Prediction Results */
  .prediction-result {
    padding: 0;
  }

  .main-prediction {
    text-align: center;
    padding: 2rem;
    background: var(--surface-1);
    border-radius: 8px;
    margin-bottom: 2rem;
  }

  .prediction-label {
    font-size: 0.9rem;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-bottom: 0.5rem;
  }

  .prediction-value {
    font-size: 2.5rem;
    margin: 0.5rem 0;
    font-weight: 700;
  }

  .confidence-text {
    font-size: 1.125rem;
    color: var(--text-secondary);
    margin-bottom: 1rem;
  }

  .analysis-summary {
    font-size: 0.95rem;
    color: var(--text-muted);
    margin: 0;
  }

  .probabilities-section {
    margin-bottom: 2rem;
  }

  .probabilities-section h5 {
    margin-bottom: 1rem;
    color: var(--text-primary);
  }

  .probability-bars {
    display: flex;
    flex-direction: column;
    gap: 1rem;
  }

  .prob-row {
    display: flex;
    align-items: center;
    gap: 1rem;
  }

  .prob-label {
    min-width: 120px;
    font-weight: 500;
    text-transform: capitalize;
    color: var(--text-secondary);
  }

  .prob-track {
    flex: 1;
    height: 32px;
    background: var(--void-1);
    border: 1px solid var(--border-subtle);
    border-radius: 6px;
    position: relative;
    overflow: hidden;
  }

  .prob-fill {
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: flex-end;
    padding-right: 0.75rem;
    transition: width 0.5s ease;
    border-radius: 4px;
  }

  .prob-value {
    min-width: 60px;
    text-align: right;
    font-weight: 600;
    font-size: 0.95rem;
  }

  /* Feature Details */
  .features-details {
    margin-top: 1.5rem;
    border: 1px solid var(--border-subtle);
    border-radius: 6px;
    padding: 0;
  }

  .features-details summary {
    padding: 1rem;
    cursor: pointer;
    font-weight: 600;
    color: var(--text-secondary);
    user-select: none;
  }

  .features-details summary:hover {
    color: var(--text-primary);
    background: var(--surface-1);
  }

  .features-details[open] summary {
    border-bottom: 1px solid var(--border-subtle);
  }

  .features-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
    gap: 0.75rem;
    padding: 1rem;
  }

  .feature-card {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.75rem;
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: 4px;
  }

  .feature-name {
    font-size: 0.85rem;
    color: var(--text-muted);
    text-transform: capitalize;
  }

  .feature-val {
    font-weight: 600;
    color: var(--text-primary);
  }

  /* Matter Selection */
  .selection-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 1rem;
  }

  .selection-count {
    font-size: 1rem;
    color: var(--text-secondary);
    margin: 0;
  }

  .matter-selector {
    margin: 1.5rem 0;
  }

  .matter-list {
    max-height: 500px;
    overflow-y: auto;
    border: 1px solid var(--border-visible);
    border-radius: 8px;
    background: var(--void-2);
  }

  .matter-item {
    display: flex;
    align-items: flex-start;
    gap: 1rem;
    padding: 1rem;
    border-bottom: 1px solid var(--border-subtle);
    cursor: pointer;
    transition: all 0.2s ease;
  }

  .matter-item:last-child {
    border-bottom: none;
  }

  .matter-item:hover {
    background: var(--surface-1);
  }

  .matter-item.selected {
    background: rgba(6, 182, 212, 0.1);
    border-left: 3px solid var(--glow-cyan);
  }

  .matter-checkbox {
    margin-top: 0.25rem;
    cursor: pointer;
    width: 18px;
    height: 18px;
  }

  .matter-content {
    flex: 1;
    min-width: 0;
  }

  .matter-header {
    display: flex;
    align-items: center;
    gap: 1rem;
    margin-bottom: 0.5rem;
  }

  .matter-id {
    font-weight: 600;
    font-family: 'JetBrains Mono', monospace;
    color: var(--glow-cyan);
  }

  .matter-date {
    font-size: 0.85rem;
    color: var(--text-muted);
  }

  .matter-metrics {
    display: flex;
    gap: 0.5rem;
    margin-bottom: 0.5rem;
    flex-wrap: wrap;
  }

  .metric-badge {
    padding: 0.25rem 0.5rem;
    border-radius: 4px;
    font-size: 0.75rem;
    font-weight: 600;
  }

  .metric-badge.toxicity {
    background: rgba(239, 68, 68, 0.2);
    color: #ef4444;
  }

  .metric-badge.nutrient {
    background: rgba(16, 185, 129, 0.2);
    color: #10b981;
  }

  .metric-badge.layers {
    background: rgba(59, 130, 246, 0.2);
    color: #3b82f6;
  }

  .matter-text {
    font-size: 0.9rem;
    color: var(--text-secondary);
    line-height: 1.5;
    margin: 0;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  /* CTA Section */
  .cta-section {
    text-align: center;
    margin-top: 3rem;
  }

  /* Prediction Explanation */
  .prediction-explanation {
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-radius: 8px;
    padding: 1.5rem;
    margin-top: 1.5rem;
  }

  .prediction-explanation h3 {
    margin-top: 0;
    margin-bottom: 1rem;
  }

  .prediction-explanation ol {
    margin: 1rem 0;
    padding-left: 1.5rem;
  }

  .prediction-explanation li {
    margin-bottom: 0.75rem;
    color: var(--text-secondary);
  }

  .insight {
    background: rgba(6, 182, 212, 0.1);
    border-left: 3px solid var(--glow-cyan);
    padding: 1rem;
    margin-top: 1.5rem;
    border-radius: 4px;
  }

  .training-info {
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-radius: 8px;
    padding: 1.5rem;
    margin-top: 1.5rem;
  }

  .training-info h3 {
    margin-top: 0;
    margin-bottom: 1rem;
  }

  .training-info ul {
    margin: 1rem 0 0 0;
    padding-left: 1.5rem;
  }

  .training-info li {
    margin-bottom: 0.75rem;
    color: var(--text-secondary);
  }

  /* Animations */
  .animate-fade-in {
    animation: fadeIn 0.3s ease-in;
  }

  @keyframes fadeIn {
    from {
      opacity: 0;
      transform: translateY(10px);
    }
    to {
      opacity: 1;
      transform: translateY(0);
    }
  }

  /* Loading State */
  .loading-text {
    color: var(--text-muted);
    text-align: center;
    padding: 2rem;
  }

  /* Scrollbar Styling */
  .matter-list::-webkit-scrollbar {
    width: 8px;
  }

  .matter-list::-webkit-scrollbar-track {
    background: var(--void-1);
  }

  .matter-list::-webkit-scrollbar-thumb {
    background: var(--border-visible);
    border-radius: 4px;
  }

  .matter-list::-webkit-scrollbar-thumb:hover {
    background: var(--glow-cyan);
  }

  /* Responsive */
  @media (max-width: 768px) {
    .page-header {
      padding: 2rem 1rem 1.5rem;
    }

    .page-header h1 {
      font-size: 2rem;
    }

    .section-content {
      padding: 1rem;
    }

    .info-card,
    .control-card {
      padding: 1.5rem;
    }

    .process-flow {
      flex-direction: column;
    }

    .process-arrow {
      transform: rotate(90deg);
    }

    .form-grid {
      grid-template-columns: 1fr;
    }

    .matter-header {
      flex-direction: column;
      align-items: flex-start;
      gap: 0.5rem;
    }
  }
</style>
