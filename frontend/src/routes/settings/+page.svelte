<script lang="ts">
  import { onMount } from 'svelte';
  import { api } from '$lib/api/client';

  interface PersonDetail {
    name: string;
    memory_count: number;
    sample_memories: Array<{
      id: string;
      date: string;
      preview: string;
      layers: string;
      toxicity: number;
      nutrient: number;
    }>;
  }

  let peopleDetails = $state<PersonDetail[]>([]);
  let aliases = $state<Record<string, string>>({});
  let newPersonName = $state('');
  let newAliasFrom = $state('');
  let newAliasTo = $state('');
  let loading = $state(false);
  let error = $state<string | null>(null);
  let successMessage = $state<string | null>(null);
  let expandedPerson = $state<string | null>(null);
  let personMemories = $state<any[]>([]);
  let loadingMemories = $state(false);

  onMount(async () => {
    await loadPeopleDetails();
  });

  async function loadPeopleDetails() {
    loading = true;
    error = null;
    try {
      const [detailsData, aliasData] = await Promise.all([
        api.getPeopleDetails(),
        api.getPeople()
      ]);
      peopleDetails = detailsData.people;
      aliases = aliasData.aliases;
    } catch (e) {
      error = e instanceof Error ? e.message : 'Failed to load people';
    } finally {
      loading = false;
    }
  }

  async function togglePersonExpand(name: string) {
    if (expandedPerson === name) {
      expandedPerson = null;
      personMemories = [];
    } else {
      expandedPerson = name;
      loadingMemories = true;
      try {
        const result = await api.getPersonMemories(name, 20);
        personMemories = result.memories;
      } catch (e) {
        console.error('Failed to load memories', e);
        personMemories = [];
      } finally {
        loadingMemories = false;
      }
    }
  }

  async function addPerson() {
    if (!newPersonName.trim()) return;
    loading = true;
    error = null;
    try {
      await api.addPerson(newPersonName.trim());
      successMessage = `Added ${newPersonName}`;
      newPersonName = '';
      await loadPeopleDetails();
      setTimeout(() => successMessage = null, 3000);
    } catch (e) {
      error = e instanceof Error ? e.message : 'Failed to add person';
    } finally {
      loading = false;
    }
  }

  async function removePerson(name: string) {
    loading = true;
    error = null;
    try {
      await api.removePerson(name);
      successMessage = `Removed ${name}`;
      await loadPeopleDetails();
      setTimeout(() => successMessage = null, 3000);
    } catch (e) {
      error = e instanceof Error ? e.message : 'Failed to remove person';
    } finally {
      loading = false;
    }
  }

  async function addAlias() {
    if (!newAliasFrom.trim() || !newAliasTo.trim()) return;
    loading = true;
    error = null;
    try {
      const result = await api.addAlias(newAliasFrom.trim(), newAliasTo.trim());
      aliases = result.aliases;
      successMessage = `Added alias ${newAliasFrom} -> ${newAliasTo}`;
      newAliasFrom = '';
      newAliasTo = '';
      setTimeout(() => successMessage = null, 3000);
    } catch (e) {
      error = e instanceof Error ? e.message : 'Failed to add alias';
    } finally {
      loading = false;
    }
  }

  async function removeAlias(alias: string) {
    loading = true;
    error = null;
    try {
      const result = await api.removeAlias(alias);
      aliases = result.aliases;
      successMessage = `Removed alias ${alias}`;
      setTimeout(() => successMessage = null, 3000);
    } catch (e) {
      error = e instanceof Error ? e.message : 'Failed to remove alias';
    } finally {
      loading = false;
    }
  }

  function handlePersonKeydown(event: KeyboardEvent) {
    if (event.key === 'Enter') addPerson();
  }

  function handleAliasKeydown(event: KeyboardEvent) {
    if (event.key === 'Enter') addAlias();
  }

  function formatLayers(layers: string): string[] {
    return layers ? layers.split('|') : [];
  }
</script>

<svelte:head>
  <title>Settings | Synthesis Pool</title>
</svelte:head>

<div class="settings-page">
  <header class="page-header">
    <h1>Settings</h1>
    <p class="subtitle">Manage people, aliases, and configuration</p>
  </header>

  {#if error}
    <div class="message error">{error}</div>
  {/if}

  {#if successMessage}
    <div class="message success">{successMessage}</div>
  {/if}

  <div class="settings-layout">
    <!-- People Section -->
    <section class="settings-section people-section">
      <h2>People</h2>
      <p class="section-desc">
        People that can be referenced in chat with @person:name.
        Click on a person to view their memories.
      </p>

      <div class="add-form">
        <input
          type="text"
          bind:value={newPersonName}
          onkeydown={handlePersonKeydown}
          placeholder="Add person name..."
          disabled={loading}
        />
        <button onclick={addPerson} disabled={loading || !newPersonName.trim()}>
          Add
        </button>
      </div>

      <div class="people-list">
        {#if loading && peopleDetails.length === 0}
          <p class="empty">Loading...</p>
        {:else if peopleDetails.length === 0}
          <p class="empty">No people added yet</p>
        {:else}
          {#each peopleDetails as person}
            <div class="person-card" class:expanded={expandedPerson === person.name}>
              <div class="person-header" onclick={() => togglePersonExpand(person.name)}>
                <div class="person-info">
                  <span class="person-name">{person.name}</span>
                  <span class="memory-count" class:has-memories={person.memory_count > 0}>
                    {person.memory_count} {person.memory_count === 1 ? 'memory' : 'memories'}
                  </span>
                </div>
                <div class="person-actions">
                  <span class="expand-icon">{expandedPerson === person.name ? '−' : '+'}</span>
                  <button
                    class="remove-btn"
                    onclick={(e) => { e.stopPropagation(); removePerson(person.name); }}
                    disabled={loading}
                    title="Remove {person.name}"
                  >
                    x
                  </button>
                </div>
              </div>

              {#if expandedPerson === person.name}
                <div class="person-memories">
                  {#if loadingMemories}
                    <p class="loading-text">Loading memories...</p>
                  {:else if personMemories.length === 0}
                    <p class="no-memories">No memories found for {person.name}</p>
                  {:else}
                    {#each personMemories as mem}
                      <div class="memory-item">
                        <div class="memory-header">
                          <span class="memory-id">{mem.id}</span>
                          <span class="memory-date">{mem.timestamp_actual}</span>
                          <div class="memory-metrics">
                            <span class="tox" title="Toxicity">T:{mem.toxicity}</span>
                            <span class="nut" title="Nutrient">N:{mem.nutrient_density}</span>
                          </div>
                        </div>
                        <div class="memory-layers">
                          {#each formatLayers(mem.layers) as layer}
                            <span class="layer-tag">{layer}</span>
                          {/each}
                        </div>
                        <div class="memory-raw">{mem.raw}</div>
                        {#if mem.tags}
                          <div class="memory-tags">{mem.tags}</div>
                        {/if}
                      </div>
                    {/each}
                  {/if}
                </div>
              {/if}
            </div>
          {/each}
        {/if}
      </div>
    </section>

    <!-- Aliases Section -->
    <section class="settings-section aliases-section">
      <h2>Aliases</h2>
      <p class="section-desc">
        Map alternate spellings or nicknames to canonical names.
      </p>

      <div class="add-form alias-form">
        <input
          type="text"
          bind:value={newAliasFrom}
          onkeydown={handleAliasKeydown}
          placeholder="Alias (e.g., Dan)"
          disabled={loading}
        />
        <span class="arrow">-></span>
        <input
          type="text"
          bind:value={newAliasTo}
          onkeydown={handleAliasKeydown}
          placeholder="Canonical (e.g., Daniel)"
          disabled={loading}
        />
        <button onclick={addAlias} disabled={loading || !newAliasFrom.trim() || !newAliasTo.trim()}>
          Add
        </button>
      </div>

      <div class="items-list">
        {#if Object.keys(aliases).length === 0}
          <p class="empty">No aliases defined</p>
        {:else}
          {#each Object.entries(aliases) as [alias, canonical]}
            <div class="list-item alias-item">
              <span class="item-name">
                <span class="alias">{alias}</span>
                <span class="arrow">-></span>
                <span class="canonical">{canonical}</span>
              </span>
              <button
                class="remove-btn"
                onclick={() => removeAlias(alias)}
                disabled={loading}
                title="Remove alias"
              >
                x
              </button>
            </div>
          {/each}
        {/if}
      </div>
    </section>
  </div>
</div>

<style>
  .settings-page {
    padding: var(--space-6);
    max-width: 1400px;
    margin: 0 auto;
  }

  .page-header {
    margin-bottom: var(--space-6);
  }

  .page-header h1 {
    font-size: var(--text-2xl);
    font-weight: 500;
    color: var(--text-primary);
    margin: 0;
  }

  .subtitle {
    font-size: var(--text-sm);
    color: var(--text-muted);
    margin: var(--space-1) 0 0 0;
  }

  .message {
    padding: var(--space-3) var(--space-4);
    border-radius: var(--radius-md);
    margin-bottom: var(--space-4);
    font-size: var(--text-sm);
  }

  .message.error {
    background: rgba(232, 90, 90, 0.1);
    border: 1px solid var(--glow-coral);
    color: var(--glow-coral);
  }

  .message.success {
    background: rgba(76, 217, 196, 0.1);
    border: 1px solid var(--glow-teal);
    color: var(--glow-teal);
  }

  .settings-layout {
    display: grid;
    grid-template-columns: 2fr 1fr;
    gap: var(--space-6);
  }

  .settings-section {
    background: var(--surface-0);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-lg);
    padding: var(--space-5);
  }

  .settings-section h2 {
    font-size: var(--text-lg);
    font-weight: 500;
    color: var(--text-primary);
    margin: 0 0 var(--space-2) 0;
  }

  .section-desc {
    font-size: var(--text-sm);
    color: var(--text-muted);
    margin: 0 0 var(--space-4) 0;
    line-height: var(--leading-relaxed);
  }

  .add-form {
    display: flex;
    gap: var(--space-2);
    margin-bottom: var(--space-4);
  }

  .add-form input {
    flex: 1;
    padding: var(--space-2) var(--space-3);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-primary);
    font-size: var(--text-sm);
  }

  .add-form input:focus {
    outline: none;
    border-color: var(--glow-cyan);
  }

  .add-form input::placeholder {
    color: var(--text-ghost);
  }

  .add-form button {
    padding: var(--space-2) var(--space-4);
    background: var(--glow-cyan);
    border: none;
    border-radius: var(--radius-md);
    color: var(--void-0);
    font-size: var(--text-sm);
    font-weight: 500;
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .add-form button:hover:not(:disabled) {
    background: var(--glow-teal);
  }

  .add-form button:disabled {
    opacity: 0.4;
    cursor: not-allowed;
  }

  .alias-form .arrow {
    color: var(--text-muted);
    font-family: var(--font-mono);
    display: flex;
    align-items: center;
  }

  /* People list */
  .people-list {
    display: flex;
    flex-direction: column;
    gap: var(--space-2);
    max-height: 600px;
    overflow-y: auto;
  }

  .person-card {
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    overflow: hidden;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .person-card:hover {
    border-color: var(--border-visible);
  }

  .person-card.expanded {
    border-color: var(--glow-cyan);
  }

  .person-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: var(--space-3) var(--space-4);
    cursor: pointer;
  }

  .person-header:hover {
    background: var(--surface-2);
  }

  .person-info {
    display: flex;
    align-items: center;
    gap: var(--space-3);
  }

  .person-name {
    font-size: var(--text-sm);
    font-weight: 500;
    color: var(--text-primary);
  }

  .memory-count {
    font-size: var(--text-xs);
    color: var(--text-ghost);
    font-family: var(--font-mono);
  }

  .memory-count.has-memories {
    color: var(--glow-teal);
  }

  .person-actions {
    display: flex;
    align-items: center;
    gap: var(--space-2);
  }

  .expand-icon {
    color: var(--text-muted);
    font-size: var(--text-lg);
    width: 24px;
    text-align: center;
  }

  .person-memories {
    padding: var(--space-4);
    border-top: 1px solid var(--border-subtle);
    background: var(--void-2);
    max-height: 400px;
    overflow-y: auto;
  }

  .loading-text, .no-memories {
    color: var(--text-muted);
    font-size: var(--text-sm);
    text-align: center;
    padding: var(--space-4);
  }

  .memory-item {
    padding: var(--space-3);
    background: var(--surface-0);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    margin-bottom: var(--space-2);
  }

  .memory-item:last-child {
    margin-bottom: 0;
  }

  .memory-header {
    display: flex;
    align-items: center;
    gap: var(--space-3);
    margin-bottom: var(--space-2);
  }

  .memory-id {
    font-family: var(--font-mono);
    font-size: var(--text-xs);
    color: var(--glow-cyan);
  }

  .memory-date {
    font-family: var(--font-mono);
    font-size: var(--text-xs);
    color: var(--text-muted);
  }

  .memory-metrics {
    margin-left: auto;
    display: flex;
    gap: var(--space-2);
    font-size: var(--text-xs);
    font-family: var(--font-mono);
  }

  .tox { color: var(--glow-coral); }
  .nut { color: var(--glow-teal); }

  .memory-layers {
    display: flex;
    gap: var(--space-1);
    margin-bottom: var(--space-2);
  }

  .layer-tag {
    padding: var(--space-1) var(--space-2);
    background: var(--surface-2);
    border-radius: var(--radius-sm);
    font-size: var(--text-xs);
    color: var(--text-secondary);
  }

  .memory-raw {
    font-size: var(--text-sm);
    color: var(--text-primary);
    line-height: var(--leading-relaxed);
    margin-bottom: var(--space-2);
  }

  .memory-tags {
    font-size: var(--text-xs);
    color: var(--text-muted);
    font-family: var(--font-mono);
  }

  /* Aliases list */
  .items-list {
    display: flex;
    flex-direction: column;
    gap: var(--space-2);
    max-height: 300px;
    overflow-y: auto;
  }

  .list-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: var(--space-2) var(--space-3);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
  }

  .list-item:hover {
    border-color: var(--border-visible);
  }

  .item-name {
    font-size: var(--text-sm);
    color: var(--text-primary);
  }

  .alias-item .item-name {
    display: flex;
    align-items: center;
    gap: var(--space-2);
  }

  .alias-item .alias {
    color: var(--glow-amber);
    font-family: var(--font-mono);
  }

  .alias-item .arrow {
    color: var(--text-ghost);
    font-family: var(--font-mono);
    font-size: var(--text-xs);
  }

  .alias-item .canonical {
    color: var(--glow-teal);
  }

  .remove-btn {
    padding: var(--space-1) var(--space-2);
    background: transparent;
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sm);
    color: var(--text-muted);
    font-size: var(--text-sm);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .remove-btn:hover:not(:disabled) {
    border-color: var(--glow-coral);
    color: var(--glow-coral);
  }

  .remove-btn:disabled {
    opacity: 0.4;
    cursor: not-allowed;
  }

  .empty {
    color: var(--text-ghost);
    font-size: var(--text-sm);
    text-align: center;
    padding: var(--space-4);
  }

  @media (max-width: 1024px) {
    .settings-layout {
      grid-template-columns: 1fr;
    }
  }
</style>
