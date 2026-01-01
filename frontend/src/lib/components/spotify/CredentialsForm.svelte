<script lang="ts">
  import { saveCredentials, spotifyLoading, spotifyError } from '$lib/stores/spotify';

  let clientId = $state('');
  let clientSecret = $state('');
  let showSecret = $state(false);

  async function handleSubmit() {
    if (!clientId || !clientSecret) return;
    const success = await saveCredentials(clientId, clientSecret);
    if (success) {
      clientId = '';
      clientSecret = '';
    }
  }
</script>

<div class="credentials-form">
  <h3>Spotify API Credentials</h3>
  <p class="muted">
    Enter your Spotify Developer credentials.
    <a href="https://developer.spotify.com/dashboard" target="_blank" rel="noopener">
      Get credentials
    </a>
  </p>

  <form onsubmit={(e) => { e.preventDefault(); handleSubmit(); }}>
    <div class="field">
      <label for="client-id">Client ID</label>
      <input
        id="client-id"
        type="text"
        bind:value={clientId}
        placeholder="Your Spotify Client ID"
        disabled={$spotifyLoading}
      />
    </div>

    <div class="field">
      <label for="client-secret">Client Secret</label>
      <div class="secret-input">
        <input
          id="client-secret"
          type={showSecret ? 'text' : 'password'}
          bind:value={clientSecret}
          placeholder="Your Spotify Client Secret"
          disabled={$spotifyLoading}
        />
        <button
          type="button"
          class="toggle-secret"
          onclick={() => showSecret = !showSecret}
        >
          {showSecret ? 'Hide' : 'Show'}
        </button>
      </div>
    </div>

    {#if $spotifyError}
      <p class="error">{$spotifyError}</p>
    {/if}

    <button
      type="submit"
      class="submit-button"
      disabled={!clientId || !clientSecret || $spotifyLoading}
    >
      {$spotifyLoading ? 'Saving...' : 'Save Credentials'}
    </button>
  </form>
</div>

<style>
  .credentials-form {
    padding: var(--space-6);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-lg);
  }

  h3 {
    margin-bottom: var(--space-2);
    color: var(--text-primary);
  }

  .muted {
    color: var(--text-muted);
    font-size: var(--text-sm);
    margin-bottom: var(--space-4);
  }

  .muted a {
    color: var(--glow-teal);
    text-decoration: none;
  }

  .muted a:hover {
    text-decoration: underline;
  }

  form {
    display: flex;
    flex-direction: column;
    gap: var(--space-4);
  }

  .field {
    display: flex;
    flex-direction: column;
    gap: var(--space-2);
  }

  label {
    font-size: var(--text-sm);
    color: var(--text-secondary);
  }

  input {
    padding: var(--space-3);
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-primary);
    font-size: var(--text-sm);
    transition: border-color var(--duration-fast) var(--ease-water);
  }

  input:focus {
    outline: none;
    border-color: var(--glow-teal);
  }

  input:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  .secret-input {
    display: flex;
    gap: var(--space-2);
  }

  .secret-input input {
    flex: 1;
  }

  .toggle-secret {
    padding: var(--space-2) var(--space-3);
    background: var(--surface-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-secondary);
    font-size: var(--text-xs);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .toggle-secret:hover {
    background: var(--surface-3);
    color: var(--text-primary);
  }

  .error {
    color: var(--glow-coral);
    font-size: var(--text-sm);
  }

  .submit-button {
    padding: var(--space-3) var(--space-5);
    background: var(--glow-teal);
    border: none;
    border-radius: var(--radius-md);
    color: var(--void-0);
    font-weight: 500;
    cursor: pointer;
    transition: all var(--duration-normal) var(--ease-water);
  }

  .submit-button:hover:not(:disabled) {
    background: var(--glow-cyan);
    box-shadow: var(--shadow-glow-md) var(--glow-cyan);
  }

  .submit-button:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }
</style>
