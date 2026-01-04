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

  // User configuration state
  let userName = $state('');
  let userNameInput = $state('');
  let savingUserName = $state(false);

  let peopleDetails = $state<PersonDetail[]>([]);
  let aliases = $state<Record<string, string>>({});
  let profiles = $state<Record<string, any>>({});
  let newPersonName = $state('');
  let newAliasFrom = $state('');
  let newAliasTo = $state('');
  let loading = $state(false);
  let error = $state<string | null>(null);
  let successMessage = $state<string | null>(null);
  let expandedPerson = $state<string | null>(null);
  let personMemories = $state<any[]>([]);
  let loadingMemories = $state(false);
  let showAliasForm = $state(false);
  let generatingProfile = $state<string | null>(null);

  // Undo state
  let recentlyRemoved = $state<{ name: string; timeout: number } | null>(null);
  let undoTimeoutId: number | null = null;

  onMount(async () => {
    await Promise.all([loadUserConfig(), loadPeopleDetails()]);
  });

  async function loadUserConfig() {
    try {
      const config = await api.getConfig();
      userName = config.user_name || '';
      userNameInput = userName;
    } catch (e) {
      console.error('Failed to load user config:', e);
    }
  }

  async function saveUserName() {
    if (userNameInput === userName) return;
    savingUserName = true;
    error = null;
    try {
      const result = await api.setUserName(userNameInput.trim());
      userName = result.user_name;
      userNameInput = userName;
      successMessage = 'Name saved';
      setTimeout(() => successMessage = null, 3000);
    } catch (e) {
      error = e instanceof Error ? e.message : 'Failed to save name';
    } finally {
      savingUserName = false;
    }
  }

  function handleUserNameKeydown(event: KeyboardEvent) {
    if (event.key === 'Enter') saveUserName();
  }

  async function loadPeopleDetails() {
    loading = true;
    error = null;
    try {
      const [detailsData, aliasData, profilesData] = await Promise.all([
        api.getPeopleDetails(),
        api.getPeople(),
        api.getProfiles()
      ]);
      peopleDetails = detailsData.people;
      aliases = aliasData.aliases;
      profiles = profilesData.profiles || {};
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
      personMemories = [];
      loadingMemories = true;
      try {
        const result = await api.getPersonMemories(name, 50);
        console.log('Loaded memories for', name, ':', result);
        personMemories = result.memories || [];
      } catch (e) {
        console.error('Failed to load memories for', name, e);
        error = `Failed to load memories: ${e instanceof Error ? e.message : 'Unknown error'}`;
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

      // Set up undo
      if (undoTimeoutId) {
        clearTimeout(undoTimeoutId);
      }
      recentlyRemoved = { name, timeout: 5 };
      undoTimeoutId = window.setTimeout(() => {
        recentlyRemoved = null;
        undoTimeoutId = null;
      }, 5000);

      if (expandedPerson === name) {
        expandedPerson = null;
        personMemories = [];
      }
      await loadPeopleDetails();
    } catch (e) {
      error = e instanceof Error ? e.message : 'Failed to remove person';
    } finally {
      loading = false;
    }
  }

  async function undoRemove() {
    if (!recentlyRemoved) return;
    const name = recentlyRemoved.name;

    if (undoTimeoutId) {
      clearTimeout(undoTimeoutId);
      undoTimeoutId = null;
    }
    recentlyRemoved = null;

    loading = true;
    try {
      await api.addPerson(name);
      successMessage = `Restored ${name}`;
      await loadPeopleDetails();
      setTimeout(() => successMessage = null, 3000);
    } catch (e) {
      error = e instanceof Error ? e.message : 'Failed to restore person';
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
      showAliasForm = false;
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

  function getPersonAlias(name: string): string | null {
    for (const [alias, canonical] of Object.entries(aliases)) {
      if (canonical === name) return alias;
    }
    return null;
  }

  async function generatePersonProfile(name: string) {
    generatingProfile = name;
    error = null;
    try {
      const result = await api.generateProfile(name);
      if (result.profile) {
        profiles = { ...profiles, [name]: result.profile };
        successMessage = `Generated profile for ${name}`;
        setTimeout(() => successMessage = null, 3000);
      } else {
        error = `No memories found for ${name}`;
      }
    } catch (e) {
      error = e instanceof Error ? e.message : 'Failed to generate profile';
    } finally {
      generatingProfile = null;
    }
  }

  function formatProfileDate(isoDate: string): string {
    const date = new Date(isoDate);
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
  }
</script>

<svelte:head>
  <title>Settings | Synthesis Pool</title>
</svelte:head>

<div class="settings-page">
  <!-- Your Settings Section -->
  <section class="your-settings-section">
    <header class="section-header">
      <h1>Settings</h1>
      <p class="subtitle">Configure your Synthesis Pool experience</p>
    </header>

    <div class="config-card">
      <div class="config-row">
        <div class="config-label">
          <span class="label-text">Your Name</span>
          <span class="label-hint">Used in personalized prompts and insights</span>
        </div>
        <div class="config-input">
          <input
            type="text"
            bind:value={userNameInput}
            onkeydown={handleUserNameKeydown}
            onblur={saveUserName}
            placeholder="Enter your name..."
            disabled={savingUserName}
          />
          {#if userNameInput !== userName}
            <button class="save-btn" onclick={saveUserName} disabled={savingUserName}>
              {savingUserName ? 'Saving...' : 'Save'}
            </button>
          {:else if userName}
            <span class="saved-indicator">Saved</span>
          {/if}
        </div>
      </div>
    </div>
  </section>

  <!-- People Management Section -->
  <section class="people-section">
    <header class="section-header">
      <div class="header-content">
        <h2>People</h2>
        <p class="subtitle">Manage people referenced in chat with @person:name</p>
      </div>
      <div class="header-actions">
        <button class="action-btn" onclick={() => showAliasForm = !showAliasForm}>
          {showAliasForm ? 'Hide Aliases' : 'Manage Aliases'}
        </button>
      </div>
    </header>

  {#if error}
    <div class="message error">{error}</div>
  {/if}

  {#if successMessage}
    <div class="message success">{successMessage}</div>
  {/if}

  {#if recentlyRemoved}
    <div class="undo-toast">
      <span>Removed {recentlyRemoved.name}</span>
      <button onclick={undoRemove}>Undo</button>
    </div>
  {/if}

  <!-- Add person form -->
  <div class="add-section">
    <input
      type="text"
      bind:value={newPersonName}
      onkeydown={handlePersonKeydown}
      placeholder="Add new person..."
      disabled={loading}
    />
    <button onclick={addPerson} disabled={loading || !newPersonName.trim()}>
      Add Person
    </button>
  </div>

  <!-- Alias management (collapsible) -->
  {#if showAliasForm}
    <div class="alias-section">
      <h3>Aliases</h3>
      <p class="alias-desc">Map alternate names to canonical names (e.g., Dan -> Daniel)</p>

      <div class="alias-form">
        <input
          type="text"
          bind:value={newAliasFrom}
          onkeydown={handleAliasKeydown}
          placeholder="Alias"
          disabled={loading}
        />
        <span class="arrow">-></span>
        <input
          type="text"
          bind:value={newAliasTo}
          onkeydown={handleAliasKeydown}
          placeholder="Canonical name"
          disabled={loading}
        />
        <button onclick={addAlias} disabled={loading || !newAliasFrom.trim() || !newAliasTo.trim()}>
          Add
        </button>
      </div>

      {#if Object.keys(aliases).length > 0}
        <div class="alias-list">
          {#each Object.entries(aliases) as [alias, canonical]}
            <span class="alias-tag">
              <span class="alias-from">{alias}</span>
              <span class="alias-arrow">-></span>
              <span class="alias-to">{canonical}</span>
              <button class="alias-remove" onclick={() => removeAlias(alias)}>x</button>
            </span>
          {/each}
        </div>
      {/if}
    </div>
  {/if}

  <!-- People grid -->
  <div class="people-grid">
    {#if loading && peopleDetails.length === 0}
      <div class="loading-state">Loading...</div>
    {:else if peopleDetails.length === 0}
      <div class="empty-state">No people added yet</div>
    {:else}
      {#each peopleDetails as person}
        <div
          class="person-tile"
          class:expanded={expandedPerson === person.name}
          class:has-memories={person.memory_count > 0}
        >
          <div
            class="tile-header"
            onclick={() => togglePersonExpand(person.name)}
            onkeydown={(e) => e.key === 'Enter' && togglePersonExpand(person.name)}
            tabindex="0"
            role="button"
          >
            <div class="tile-info">
              <span class="person-name">{person.name}</span>
              {#if getPersonAlias(person.name)}
                <span class="person-alias">aka {getPersonAlias(person.name)}</span>
              {/if}
            </div>
            <div class="tile-meta">
              <span class="memory-count">{person.memory_count}</span>
              <button
                class="remove-btn"
                onclick={(e) => { e.stopPropagation(); removePerson(person.name); }}
                disabled={loading}
                title="Remove"
              >
                x
              </button>
            </div>
          </div>

          {#if expandedPerson === person.name}
            <div class="tile-content">
              <!-- Profile Section -->
              <div class="profile-section">
                <div class="profile-header">
                  <h4>Profile</h4>
                  <button
                    class="generate-btn"
                    onclick={() => generatePersonProfile(person.name)}
                    disabled={generatingProfile === person.name}
                  >
                    {#if generatingProfile === person.name}
                      Generating...
                    {:else if profiles[person.name]}
                      Regenerate
                    {:else}
                      Generate Profile
                    {/if}
                  </button>
                </div>
                {#if profiles[person.name]}
                  <div class="profile-content">
                    <pre class="profile-text">{profiles[person.name].content}</pre>
                    <div class="profile-meta">
                      Based on {profiles[person.name].memory_count} memories | Generated {formatProfileDate(profiles[person.name].generated_at)}
                    </div>
                  </div>
                {:else}
                  <div class="no-profile">No profile generated yet</div>
                {/if}
              </div>

              <!-- Memories Section -->
              <div class="memories-section">
                <h4>Memories ({person.memory_count})</h4>
                {#if loadingMemories}
                  <div class="loading-memories">Loading memories...</div>
                {:else if personMemories.length === 0}
                  <div class="no-memories">No memories found</div>
                {:else}
                  <div class="memories-list">
                    {#each personMemories as mem}
                      <div class="memory-card">
                        <div class="memory-meta">
                          <span class="memory-id">{mem.id}</span>
                          <span class="memory-date">{mem.timestamp_actual}</span>
                          <span class="memory-scores">
                            <span class="tox">T{mem.toxicity ?? 0}</span>
                            <span class="nut">N{mem.nutrient_density ?? 0}</span>
                          </span>
                        </div>
                        <div class="memory-layers">
                          {#each formatLayers(mem.layers) as layer}
                            <span class="layer">{layer}</span>
                          {/each}
                        </div>
                        <div class="memory-content">{mem.raw}</div>
                        {#if mem.tags}
                          <div class="memory-tags">{mem.tags}</div>
                        {/if}
                      </div>
                    {/each}
                  </div>
                {/if}
              </div>
            </div>
          {/if}
        </div>
      {/each}
    {/if}
  </div>
  </section>
</div>

<style>
  .settings-page {
    padding: var(--space-6);
    max-width: 1200px;
    margin: 0 auto;
    display: flex;
    flex-direction: column;
    gap: var(--space-8);
  }

  /* Your Settings Section */
  .your-settings-section {
    display: flex;
    flex-direction: column;
    gap: var(--space-4);
  }

  .section-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
  }

  .section-header h1 {
    font-size: var(--text-2xl);
    font-weight: 500;
    color: var(--text-primary);
    margin: 0;
  }

  .section-header h2 {
    font-size: var(--text-xl);
    font-weight: 500;
    color: var(--text-primary);
    margin: 0;
  }

  .config-card {
    background: var(--surface-0);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-lg);
    padding: var(--space-5);
  }

  .config-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: var(--space-4);
  }

  .config-label {
    display: flex;
    flex-direction: column;
    gap: var(--space-1);
  }

  .label-text {
    font-size: var(--text-base);
    font-weight: 500;
    color: var(--text-primary);
  }

  .label-hint {
    font-size: var(--text-xs);
    color: var(--text-muted);
  }

  .config-input {
    display: flex;
    align-items: center;
    gap: var(--space-3);
  }

  .config-input input {
    padding: var(--space-3) var(--space-4);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-primary);
    font-size: var(--text-sm);
    min-width: 200px;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .config-input input:focus {
    outline: none;
    border-color: var(--glow-cyan);
  }

  .config-input input::placeholder {
    color: var(--text-ghost);
  }

  .save-btn {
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

  .save-btn:hover:not(:disabled) {
    background: var(--glow-teal);
  }

  .save-btn:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  .saved-indicator {
    font-size: var(--text-xs);
    color: var(--glow-teal);
    padding: var(--space-1) var(--space-2);
  }

  /* People Section */
  .people-section {
    display: flex;
    flex-direction: column;
    gap: var(--space-4);
  }

  .page-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: var(--space-5);
  }

  .header-content h1 {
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

  .action-btn {
    padding: var(--space-2) var(--space-4);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-secondary);
    font-size: var(--text-sm);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .action-btn:hover {
    background: var(--surface-2);
    border-color: var(--border-visible);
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

  /* Undo toast */
  .undo-toast {
    position: fixed;
    bottom: var(--space-6);
    left: 50%;
    transform: translateX(-50%);
    display: flex;
    align-items: center;
    gap: var(--space-4);
    padding: var(--space-3) var(--space-5);
    background: var(--void-3);
    border: 1px solid var(--border-visible);
    border-radius: var(--radius-lg);
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.4);
    z-index: 100;
    animation: slideUp 0.2s ease-out;
  }

  @keyframes slideUp {
    from {
      opacity: 0;
      transform: translateX(-50%) translateY(20px);
    }
    to {
      opacity: 1;
      transform: translateX(-50%) translateY(0);
    }
  }

  .undo-toast span {
    font-size: var(--text-sm);
    color: var(--text-secondary);
  }

  .undo-toast button {
    padding: var(--space-1) var(--space-3);
    background: var(--glow-amber);
    border: none;
    border-radius: var(--radius-md);
    color: var(--void-0);
    font-size: var(--text-sm);
    font-weight: 500;
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .undo-toast button:hover {
    background: var(--glow-coral);
  }

  /* Add section */
  .add-section {
    display: flex;
    gap: var(--space-3);
    margin-bottom: var(--space-5);
  }

  .add-section input {
    flex: 1;
    max-width: 300px;
    padding: var(--space-3) var(--space-4);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-primary);
    font-size: var(--text-sm);
  }

  .add-section input:focus {
    outline: none;
    border-color: var(--glow-cyan);
  }

  .add-section input::placeholder {
    color: var(--text-ghost);
  }

  .add-section button {
    padding: var(--space-3) var(--space-5);
    background: var(--glow-cyan);
    border: none;
    border-radius: var(--radius-md);
    color: var(--void-0);
    font-size: var(--text-sm);
    font-weight: 500;
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .add-section button:hover:not(:disabled) {
    background: var(--glow-teal);
  }

  .add-section button:disabled {
    opacity: 0.4;
    cursor: not-allowed;
  }

  /* Alias section */
  .alias-section {
    background: var(--surface-0);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-lg);
    padding: var(--space-4);
    margin-bottom: var(--space-5);
  }

  .alias-section h3 {
    font-size: var(--text-sm);
    font-weight: 500;
    color: var(--text-primary);
    margin: 0 0 var(--space-1) 0;
  }

  .alias-desc {
    font-size: var(--text-xs);
    color: var(--text-muted);
    margin: 0 0 var(--space-3) 0;
  }

  .alias-form {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    margin-bottom: var(--space-3);
  }

  .alias-form input {
    flex: 1;
    max-width: 150px;
    padding: var(--space-2) var(--space-3);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-primary);
    font-size: var(--text-sm);
  }

  .alias-form input:focus {
    outline: none;
    border-color: var(--glow-cyan);
  }

  .alias-form .arrow {
    color: var(--text-muted);
    font-family: var(--font-mono);
    font-size: var(--text-sm);
  }

  .alias-form button {
    padding: var(--space-2) var(--space-4);
    background: var(--surface-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-primary);
    font-size: var(--text-sm);
    cursor: pointer;
  }

  .alias-form button:hover:not(:disabled) {
    border-color: var(--glow-cyan);
  }

  .alias-list {
    display: flex;
    flex-wrap: wrap;
    gap: var(--space-2);
  }

  .alias-tag {
    display: inline-flex;
    align-items: center;
    gap: var(--space-2);
    padding: var(--space-1) var(--space-3);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-full);
    font-size: var(--text-xs);
  }

  .alias-from {
    color: var(--glow-amber);
    font-family: var(--font-mono);
  }

  .alias-arrow {
    color: var(--text-ghost);
  }

  .alias-to {
    color: var(--glow-teal);
  }

  .alias-remove {
    padding: 0 var(--space-1);
    background: none;
    border: none;
    color: var(--text-ghost);
    cursor: pointer;
    font-size: var(--text-xs);
  }

  .alias-remove:hover {
    color: var(--glow-coral);
  }

  /* People grid */
  .people-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
    gap: var(--space-3);
  }

  .loading-state, .empty-state {
    grid-column: 1 / -1;
    text-align: center;
    padding: var(--space-8);
    color: var(--text-muted);
  }

  .person-tile {
    background: var(--surface-0);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-lg);
    overflow: hidden;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .person-tile:hover {
    border-color: var(--border-visible);
  }

  .person-tile.expanded {
    grid-column: 1 / -1;
    border-color: var(--glow-cyan);
  }

  .person-tile.has-memories .memory-count {
    color: var(--glow-teal);
  }

  .tile-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    width: 100%;
    padding: var(--space-4);
    background: none;
    cursor: pointer;
    text-align: left;
    color: inherit;
  }

  .tile-header:focus {
    outline: 1px solid var(--glow-cyan);
    outline-offset: -1px;
  }

  .tile-header:hover {
    background: var(--surface-1);
  }

  .tile-info {
    display: flex;
    flex-direction: column;
    gap: var(--space-1);
  }

  .person-name {
    font-size: var(--text-base);
    font-weight: 500;
    color: var(--text-primary);
  }

  .person-alias {
    font-size: var(--text-xs);
    color: var(--text-ghost);
    font-style: italic;
  }

  .tile-meta {
    display: flex;
    align-items: center;
    gap: var(--space-2);
  }

  .memory-count {
    font-size: var(--text-lg);
    font-weight: 600;
    font-family: var(--font-mono);
    color: var(--text-ghost);
  }

  .remove-btn {
    padding: var(--space-1) var(--space-2);
    background: transparent;
    border: 1px solid transparent;
    border-radius: var(--radius-sm);
    color: var(--text-ghost);
    font-size: var(--text-sm);
    cursor: pointer;
    opacity: 0;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .tile-header:hover .remove-btn {
    opacity: 1;
  }

  .remove-btn:hover {
    border-color: var(--glow-coral);
    color: var(--glow-coral);
  }

  /* Expanded content */
  .tile-content {
    border-top: 1px solid var(--border-subtle);
    padding: var(--space-4);
    background: var(--void-2);
    max-height: 600px;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    gap: var(--space-5);
  }

  /* Profile section */
  .profile-section {
    padding-bottom: var(--space-4);
    border-bottom: 1px solid var(--border-subtle);
  }

  .profile-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: var(--space-3);
  }

  .profile-header h4,
  .memories-section h4 {
    font-size: var(--text-sm);
    font-weight: 500;
    color: var(--text-secondary);
    margin: 0;
    text-transform: uppercase;
    letter-spacing: 0.05em;
  }

  .generate-btn {
    padding: var(--space-1) var(--space-3);
    background: var(--surface-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-secondary);
    font-size: var(--text-xs);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .generate-btn:hover:not(:disabled) {
    border-color: var(--glow-violet);
    color: var(--glow-violet);
  }

  .generate-btn:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  .profile-content {
    background: var(--surface-0);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    padding: var(--space-4);
  }

  .profile-text {
    font-family: var(--font-sans);
    font-size: var(--text-sm);
    color: var(--text-primary);
    line-height: var(--leading-relaxed);
    white-space: pre-wrap;
    word-wrap: break-word;
    margin: 0;
  }

  .profile-meta {
    margin-top: var(--space-3);
    padding-top: var(--space-3);
    border-top: 1px solid var(--border-subtle);
    font-size: var(--text-xs);
    color: var(--text-muted);
    font-family: var(--font-mono);
  }

  .no-profile {
    padding: var(--space-4);
    text-align: center;
    color: var(--text-ghost);
    font-size: var(--text-sm);
    background: var(--surface-0);
    border: 1px dashed var(--border-subtle);
    border-radius: var(--radius-md);
  }

  /* Memories section */
  .memories-section h4 {
    margin-bottom: var(--space-3);
  }

  .loading-memories, .no-memories {
    text-align: center;
    padding: var(--space-4);
    color: var(--text-muted);
    font-size: var(--text-sm);
  }

  .memories-list {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
    gap: var(--space-3);
  }

  .memory-card {
    padding: var(--space-4);
    background: var(--surface-0);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
  }

  .memory-meta {
    display: flex;
    align-items: center;
    gap: var(--space-3);
    margin-bottom: var(--space-2);
    font-size: var(--text-xs);
    font-family: var(--font-mono);
  }

  .memory-id {
    color: var(--glow-cyan);
  }

  .memory-date {
    color: var(--text-muted);
  }

  .memory-scores {
    margin-left: auto;
    display: flex;
    gap: var(--space-2);
  }

  .tox { color: var(--glow-coral); }
  .nut { color: var(--glow-teal); }

  .memory-layers {
    display: flex;
    flex-wrap: wrap;
    gap: var(--space-1);
    margin-bottom: var(--space-3);
  }

  .layer {
    padding: var(--space-1) var(--space-2);
    background: var(--surface-2);
    border-radius: var(--radius-sm);
    font-size: var(--text-xs);
    color: var(--text-secondary);
  }

  .memory-content {
    font-size: var(--text-sm);
    color: var(--text-primary);
    line-height: var(--leading-relaxed);
    margin-bottom: var(--space-2);
  }

  .memory-tags {
    font-size: var(--text-xs);
    color: var(--text-muted);
    font-family: var(--font-mono);
    word-break: break-word;
  }

  @media (max-width: 768px) {
    .page-header {
      flex-direction: column;
      gap: var(--space-3);
    }

    .add-section {
      flex-direction: column;
    }

    .add-section input {
      max-width: none;
    }

    .alias-form {
      flex-wrap: wrap;
    }

    .alias-form input {
      max-width: none;
      flex: 1 1 100px;
    }

    .people-grid {
      grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
    }

    .memories-list {
      grid-template-columns: 1fr;
    }
  }
</style>
