<script lang="ts">
  let activeSection = $state<string | null>('overview');

  const sections = [
    { id: 'overview', title: 'Overview', icon: '◉' },
    { id: 'concepts', title: 'Core Concepts', icon: '◈' },
    { id: 'matter', title: 'Memory Matter', icon: '◍' },
    { id: 'synthesis', title: 'Synthesis', icon: '◇' },
    { id: 'chat', title: 'Chat & Oracle', icon: '◌' },
    { id: 'ingest', title: 'Adding Memories', icon: '↓' },
    { id: 'workflow', title: 'Typical Workflow', icon: '◬' },
  ];

  function setSection(id: string) {
    activeSection = id;
  }
</script>

<svelte:head>
  <title>Handbook | Synthesis Pool</title>
</svelte:head>

<div class="handbook-page">
  <header class="page-header">
    <h1>Handbook</h1>
    <p class="subtitle">Learn how to use Synthesis Pool</p>
  </header>

  <div class="handbook-layout">
    <!-- Navigation sidebar -->
    <nav class="handbook-nav">
      {#each sections as section}
        <button
          class="nav-item"
          class:active={activeSection === section.id}
          onclick={() => setSection(section.id)}
        >
          <span class="nav-icon">{section.icon}</span>
          <span class="nav-label">{section.title}</span>
        </button>
      {/each}
    </nav>

    <!-- Content area -->
    <main class="handbook-content surface p-6">
      {#if activeSection === 'overview'}
        <section class="content-section">
          <h2>What is Synthesis Pool?</h2>
          <p>
            Synthesis Pool is a personal data archaeology system that helps you process, understand,
            and transform your life experiences. It treats memories and journal entries as raw material
            ("memory matter") that can be analyzed, connected, and synthesized into insights.
          </p>

          <h3>Key Features</h3>
          <ul>
            <li><strong>Memory Matter:</strong> Store and analyze memories with emotional metadata (toxicity, nutrient density)</li>
            <li><strong>AI-Powered Analysis:</strong> Chat with your memories using a local LLM (Ollama)</li>
            <li><strong>Pattern Recognition:</strong> Discover recurring themes across your experiences</li>
            <li><strong>Synthesis:</strong> Distill multiple memories into actionable insights</li>
            <li><strong>Privacy First:</strong> Everything runs locally - your data never leaves your machine</li>
          </ul>

          <h3>The Metaphor</h3>
          <p>
            Think of your memories as organic material in a biological pool. Some memories are toxic
            (painful experiences), others are nutrient-rich (growth moments). The pool processes this
            matter over time, and you can harvest synthesized insights - medicine for healing,
            material for building, fuel for motivation, or toxins to be processed carefully.
          </p>
        </section>

      {:else if activeSection === 'concepts'}
        <section class="content-section">
          <h2>Core Concepts</h2>

          <div class="concept-card">
            <h3>Memory Matter</h3>
            <p>
              Raw memories fed into the pool. Each piece of matter has:
            </p>
            <ul>
              <li><strong>Layers:</strong> Life areas affected (work, self, relational, environmental, financial)</li>
              <li><strong>Toxicity (0-5):</strong> Emotional pain level</li>
              <li><strong>Nutrient Density (0-5):</strong> Growth/insight potential</li>
              <li><strong>Decay State:</strong> Fresh, composting, or inert</li>
              <li><strong>Tags:</strong> Searchable keywords and patterns</li>
            </ul>
          </div>

          <div class="concept-card">
            <h3>Pool Health</h3>
            <p>
              The overall state of your memory pool, determined by analyzing all matter:
            </p>
            <ul>
              <li><strong>Thriving:</strong> Balanced, healthy processing</li>
              <li><strong>Stressed:</strong> Elevated toxicity or processing backlog</li>
              <li><strong>Traumatized:</strong> High toxicity requiring attention</li>
              <li><strong>Dissociated:</strong> Temporal gaps or disconnected experiences</li>
            </ul>
          </div>

          <div class="concept-card">
            <h3>Synthesis Outputs</h3>
            <p>
              When patterns emerge from multiple memories, they can be synthesized into:
            </p>
            <ul>
              <li><strong>Medicine:</strong> Healing insights and coping strategies</li>
              <li><strong>Material:</strong> Building blocks for future growth</li>
              <li><strong>Fuel:</strong> Motivation and energy sources</li>
              <li><strong>Toxin:</strong> Patterns requiring careful processing</li>
            </ul>
          </div>
        </section>

      {:else if activeSection === 'matter'}
        <section class="content-section">
          <h2>Working with Memory Matter</h2>

          <h3>Adding Memories</h3>
          <p>There are several ways to add memories to your pool:</p>
          <ul>
            <li><strong>Ingest:</strong> Paste raw journal text and let the AI parse it into structured entries</li>
            <li><strong>Import:</strong> Upload CSV files with pre-structured memory data</li>
            <li><strong>Manual Entry:</strong> Create individual entries through the Matter page</li>
            <li><strong>Vision:</strong> Process photos and extract memory content</li>
          </ul>

          <h3>Understanding Metrics</h3>
          <div class="metric-explanation">
            <h4>Toxicity (0-5)</h4>
            <p>
              How emotionally painful is this memory? A 0 is neutral or positive,
              a 5 represents severe trauma or ongoing harm.
            </p>
          </div>
          <div class="metric-explanation">
            <h4>Nutrient Density (0-5)</h4>
            <p>
              How much growth potential does this memory hold? A 0 is mundane,
              a 5 represents profound insight or transformation potential.
            </p>
          </div>

          <h3>Layers</h3>
          <p>Memories can span multiple life areas:</p>
          <ul>
            <li><strong>Work:</strong> Career, professional development, job experiences</li>
            <li><strong>Self:</strong> Personal identity, mental health, individual growth</li>
            <li><strong>Relational:</strong> Relationships, family, friendships, romantic</li>
            <li><strong>Environmental:</strong> Living space, location, physical surroundings</li>
            <li><strong>Financial:</strong> Money, resources, economic concerns</li>
          </ul>
        </section>

      {:else if activeSection === 'synthesis'}
        <section class="content-section">
          <h2>Creating Synthesis</h2>

          <p>
            Synthesis is the process of distilling multiple related memories into a single,
            actionable insight. When you notice patterns across your experiences, you can
            synthesize them.
          </p>

          <h3>When to Synthesize</h3>
          <ul>
            <li>Multiple memories share a common theme or lesson</li>
            <li>A pattern keeps recurring that you want to name and understand</li>
            <li>You've processed difficult experiences and found meaning</li>
            <li>The Bacteria tool suggests related memories for synthesis</li>
          </ul>

          <h3>Synthesis Types</h3>
          <div class="type-grid">
            <div class="type-card medicine">
              <h4>Medicine</h4>
              <p>Healing insights, coping strategies, recovery wisdom</p>
            </div>
            <div class="type-card material">
              <h4>Material</h4>
              <p>Building blocks, skills learned, resources gained</p>
            </div>
            <div class="type-card fuel">
              <h4>Fuel</h4>
              <p>Motivation sources, energy, driving forces</p>
            </div>
            <div class="type-card toxin">
              <h4>Toxin</h4>
              <p>Harmful patterns to avoid, warnings, cautionary lessons</p>
            </div>
          </div>

          <h3>Concentration (1-5)</h3>
          <p>
            How potent is this synthesis? A concentration of 1 is a mild observation,
            while 5 represents a fundamental life lesson or core truth.
          </p>
        </section>

      {:else if activeSection === 'chat'}
        <section class="content-section">
          <h2>Chat and Oracle</h2>

          <h3>Chat</h3>
          <p>
            The Chat feature lets you have a conversation with your memories using a local AI.
            It can help you explore patterns, process experiences, and gain insights.
          </p>

          <h4>Special Commands</h4>
          <ul>
            <li><code>@person:name</code> - Reference a specific person in your memories</li>
            <li><code>@layer:work</code> - Focus on a specific life layer</li>
            <li><code>@memory:mm_001</code> - Reference a specific memory by ID</li>
            <li><code>/focus layer:work</code> - Set ongoing context filter</li>
          </ul>

          <h3>Oracle</h3>
          <p>
            The Oracle provides seven specialized analysis modes for deep exploration:
          </p>
          <ul>
            <li><strong>Pattern Analysis:</strong> Examine recurring themes</li>
            <li><strong>Temporal Analysis:</strong> Explore gaps and time periods</li>
            <li><strong>Entity Analysis:</strong> Deep dive on specific people</li>
            <li><strong>Compression Origin:</strong> Find the root of recurring pain</li>
            <li><strong>Nutrient Expansion:</strong> Amplify positive experiences</li>
            <li><strong>Synthesis Dialogue:</strong> Compare and contrast insights</li>
            <li><strong>Behavioral Archaeology:</strong> Trace decision patterns</li>
          </ul>
        </section>

      {:else if activeSection === 'ingest'}
        <section class="content-section">
          <h2>Adding Memories</h2>

          <h3>Ingest (Recommended for New Users)</h3>
          <p>
            The Ingest tool is the easiest way to add memories. Simply paste raw text from
            journal entries, notes, or stream-of-consciousness writing. The AI will:
          </p>
          <ul>
            <li>Parse your text into individual memory entries</li>
            <li>Detect dates, people, and emotional content</li>
            <li>Suggest appropriate layers and tags</li>
            <li>Estimate toxicity and nutrient density</li>
          </ul>
          <p>You can review and edit before saving to the pool.</p>

          <h3>Import (CSV)</h3>
          <p>
            For structured data, use the Import tool. Your CSV should include:
          </p>
          <code class="code-block">timestamp_actual, source_type, raw, layers, tags, toxicity, nutrient_density</code>
          <p>Optional columns: timestamp_confidence, source_date, decay_state, pool_reaction, linked_matter</p>

          <h3>Vision</h3>
          <p>
            Upload photos to extract visual memories. The AI will analyze images and
            create memory entries based on what it sees. Great for:
          </p>
          <ul>
            <li>Journal pages and handwritten notes</li>
            <li>Screenshots of meaningful messages</li>
            <li>Photos with emotional significance</li>
          </ul>
        </section>

      {:else if activeSection === 'workflow'}
        <section class="content-section">
          <h2>Typical Workflow</h2>

          <div class="workflow-steps">
            <div class="workflow-step">
              <div class="step-number">1</div>
              <div class="step-content">
                <h4>Setup</h4>
                <p>Go to Settings and enter your name. This personalizes the AI prompts.</p>
              </div>
            </div>

            <div class="workflow-step">
              <div class="step-number">2</div>
              <div class="step-content">
                <h4>Feed Memories</h4>
                <p>
                  Use Ingest to paste journal entries, or Import to upload CSV data.
                  Start with recent memories and work backward over time.
                </p>
              </div>
            </div>

            <div class="workflow-step">
              <div class="step-number">3</div>
              <div class="step-content">
                <h4>Observe</h4>
                <p>
                  Check the main dashboard to see pool health.
                  Create snapshots to track how your pool evolves.
                </p>
              </div>
            </div>

            <div class="workflow-step">
              <div class="step-number">4</div>
              <div class="step-content">
                <h4>Explore</h4>
                <p>
                  Use Chat to ask questions about your experiences.
                  Use Oracle for deeper analysis of patterns and people.
                </p>
              </div>
            </div>

            <div class="workflow-step">
              <div class="step-number">5</div>
              <div class="step-content">
                <h4>Synthesize</h4>
                <p>
                  When patterns emerge, create synthesis outputs.
                  Use Bacteria to find clusters of related memories automatically.
                </p>
              </div>
            </div>

            <div class="workflow-step">
              <div class="step-number">6</div>
              <div class="step-content">
                <h4>Repeat</h4>
                <p>
                  Regularly add new memories and revisit the pool.
                  Over time, deeper patterns and insights will emerge.
                </p>
              </div>
            </div>
          </div>
        </section>
      {/if}
    </main>
  </div>
</div>

<style>
  .handbook-page {
    max-width: 1200px;
    margin: 0 auto;
  }

  .page-header {
    margin-bottom: var(--space-6);
  }

  .page-header h1 {
    font-size: var(--text-2xl);
    margin-bottom: var(--space-2);
  }

  .subtitle {
    color: var(--text-muted);
    font-size: var(--text-sm);
  }

  .handbook-layout {
    display: grid;
    grid-template-columns: 200px 1fr;
    gap: var(--space-6);
  }

  .handbook-nav {
    display: flex;
    flex-direction: column;
    gap: var(--space-2);
  }

  .nav-item {
    display: flex;
    align-items: center;
    gap: var(--space-3);
    padding: var(--space-3) var(--space-4);
    background: var(--surface-0);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-secondary);
    font-size: var(--text-sm);
    cursor: pointer;
    text-align: left;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .nav-item:hover {
    background: var(--surface-1);
    border-color: var(--border-visible);
  }

  .nav-item.active {
    background: var(--surface-2);
    border-color: var(--glow-cyan);
    color: var(--glow-cyan);
  }

  .nav-icon {
    font-size: var(--text-lg);
  }

  .handbook-content {
    min-height: 600px;
  }

  .content-section h2 {
    font-size: var(--text-xl);
    margin-bottom: var(--space-4);
    color: var(--text-primary);
    border-bottom: 1px solid var(--border-subtle);
    padding-bottom: var(--space-3);
  }

  .content-section h3 {
    font-size: var(--text-base);
    margin-top: var(--space-6);
    margin-bottom: var(--space-3);
    color: var(--text-primary);
  }

  .content-section h4 {
    font-size: var(--text-sm);
    margin-top: var(--space-4);
    margin-bottom: var(--space-2);
    color: var(--text-secondary);
  }

  .content-section p {
    color: var(--text-secondary);
    line-height: 1.6;
    margin-bottom: var(--space-3);
  }

  .content-section ul {
    margin: 0 0 var(--space-4) 0;
    padding-left: var(--space-5);
    color: var(--text-secondary);
  }

  .content-section li {
    margin-bottom: var(--space-2);
    line-height: 1.5;
  }

  .content-section code {
    background: var(--surface-1);
    padding: var(--space-1) var(--space-2);
    border-radius: var(--radius-sm);
    font-family: var(--font-mono);
    font-size: var(--text-sm);
    color: var(--glow-amber);
  }

  .code-block {
    display: block;
    padding: var(--space-3);
    margin: var(--space-3) 0;
    white-space: pre-wrap;
    word-break: break-all;
  }

  .concept-card {
    background: var(--surface-1);
    padding: var(--space-4);
    border-radius: var(--radius-md);
    margin-bottom: var(--space-4);
    border-left: 3px solid var(--glow-cyan);
  }

  .concept-card h3 {
    margin-top: 0;
    color: var(--glow-cyan);
  }

  .metric-explanation {
    background: var(--surface-1);
    padding: var(--space-3);
    border-radius: var(--radius-md);
    margin-bottom: var(--space-3);
  }

  .metric-explanation h4 {
    margin-top: 0;
    color: var(--text-primary);
  }

  .metric-explanation p {
    margin: 0;
  }

  .type-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: var(--space-3);
    margin: var(--space-4) 0;
  }

  .type-card {
    padding: var(--space-4);
    border-radius: var(--radius-md);
    background: var(--surface-1);
  }

  .type-card h4 {
    margin: 0 0 var(--space-2) 0;
  }

  .type-card p {
    margin: 0;
    font-size: var(--text-sm);
  }

  .type-card.medicine { border-left: 3px solid var(--glow-teal); }
  .type-card.medicine h4 { color: var(--glow-teal); }

  .type-card.material { border-left: 3px solid var(--glow-amber); }
  .type-card.material h4 { color: var(--glow-amber); }

  .type-card.fuel { border-left: 3px solid var(--glow-violet); }
  .type-card.fuel h4 { color: var(--glow-violet); }

  .type-card.toxin { border-left: 3px solid var(--glow-coral); }
  .type-card.toxin h4 { color: var(--glow-coral); }

  .workflow-steps {
    display: flex;
    flex-direction: column;
    gap: var(--space-4);
    margin-top: var(--space-4);
  }

  .workflow-step {
    display: flex;
    gap: var(--space-4);
    align-items: flex-start;
  }

  .step-number {
    width: 32px;
    height: 32px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--glow-cyan);
    color: var(--void-0);
    border-radius: 50%;
    font-weight: 600;
    flex-shrink: 0;
  }

  .step-content {
    flex: 1;
    padding: var(--space-3);
    background: var(--surface-1);
    border-radius: var(--radius-md);
  }

  .step-content h4 {
    margin: 0 0 var(--space-2) 0;
    color: var(--text-primary);
  }

  .step-content p {
    margin: 0;
    font-size: var(--text-sm);
  }

  @media (max-width: 768px) {
    .handbook-layout {
      grid-template-columns: 1fr;
    }

    .handbook-nav {
      flex-direction: row;
      flex-wrap: wrap;
    }

    .nav-item {
      flex: 1 1 auto;
      min-width: 100px;
      justify-content: center;
    }

    .nav-label {
      display: none;
    }

    .type-grid {
      grid-template-columns: 1fr;
    }
  }
</style>
