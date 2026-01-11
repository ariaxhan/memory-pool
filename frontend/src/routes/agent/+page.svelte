<script lang="ts">
  import AgentPanel from '$lib/components/agent/AgentPanel.svelte';
</script>

<svelte:head>
  <title>Agent | Memory Pool</title>
</svelte:head>

<div class="agent-page">
  <div class="agent-container">
    <AgentPanel />
  </div>

  <aside class="agent-sidebar">
    <section class="info-section">
      <h3>Claude Agent</h3>
      <p>
        The agent has full access to your memory pool and can perform complex
        analysis, pattern discovery, and data operations.
      </p>
    </section>

    <section class="info-section">
      <h3>Presets</h3>
      <dl>
        <dt>Read Only</dt>
        <dd>Safe analysis mode. Can read and search files but not modify anything.</dd>

        <dt>Data Ops</dt>
        <dd>Can read and write CSV files. Use for memory updates and bulk operations.</dd>

        <dt>Full Access</dt>
        <dd>Complete system access including bash commands and web search.</dd>
      </dl>
    </section>

    <section class="info-section">
      <h3>Example Queries</h3>
      <ul class="example-queries">
        <li>Analyze patterns in my relationship with [name]</li>
        <li>Find memories with toxicity above 4</li>
        <li>Show me temporal gaps in my memory timeline</li>
        <li>What recurring patterns appear in my work layer?</li>
        <li>Create a synthesis from high-nutrient memories</li>
      </ul>
    </section>
  </aside>
</div>

<style>
  .agent-page {
    display: grid;
    grid-template-columns: 1fr 300px;
    gap: var(--space-4);
    height: calc(100vh - 80px);
    padding: var(--space-4);
    max-width: 1400px;
    margin: 0 auto;
  }

  .agent-container {
    height: 100%;
    min-height: 0;
  }

  .agent-sidebar {
    display: flex;
    flex-direction: column;
    gap: var(--space-4);
    overflow-y: auto;
  }

  .info-section {
    background: var(--void-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--space-2);
    padding: var(--space-4);
  }

  .info-section h3 {
    margin: 0 0 var(--space-3) 0;
    font-size: 0.875rem;
    color: var(--glow-amber);
    text-transform: uppercase;
    letter-spacing: 0.05em;
  }

  .info-section p {
    margin: 0;
    font-size: 0.875rem;
    color: var(--text-secondary);
    line-height: 1.6;
  }

  .info-section dl {
    margin: 0;
    display: flex;
    flex-direction: column;
    gap: var(--space-3);
  }

  .info-section dt {
    font-weight: 500;
    color: var(--text-primary);
    font-size: 0.875rem;
  }

  .info-section dd {
    margin: var(--space-1) 0 0 0;
    font-size: 0.75rem;
    color: var(--text-muted);
    line-height: 1.5;
  }

  .example-queries {
    margin: 0;
    padding: 0;
    list-style: none;
    display: flex;
    flex-direction: column;
    gap: var(--space-2);
  }

  .example-queries li {
    font-size: 0.75rem;
    color: var(--text-secondary);
    padding: var(--space-2);
    background: var(--void-0);
    border-radius: var(--space-1);
    border: 1px solid var(--border-subtle);
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .example-queries li:hover {
    border-color: var(--glow-cyan);
    color: var(--text-primary);
  }

  @media (max-width: 900px) {
    .agent-page {
      grid-template-columns: 1fr;
      grid-template-rows: 1fr auto;
    }

    .agent-sidebar {
      flex-direction: row;
      flex-wrap: wrap;
    }

    .info-section {
      flex: 1;
      min-width: 250px;
    }
  }
</style>
