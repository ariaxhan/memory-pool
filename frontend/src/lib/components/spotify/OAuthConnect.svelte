<script lang="ts">
  import {
    spotifyConnected,
    spotifyLoading,
    spotifyError,
    connectSpotify,
    disconnectSpotify
  } from '$lib/stores/spotify';
</script>

<div class="oauth-connect">
  <div class="status">
    <span class="status-indicator" class:connected={$spotifyConnected}></span>
    <span class="status-text">
      {$spotifyConnected ? 'Connected to Spotify' : 'Not connected'}
    </span>
  </div>

  {#if $spotifyError}
    <p class="error">{$spotifyError}</p>
  {/if}

  <div class="actions">
    {#if $spotifyConnected}
      <button
        class="disconnect-button"
        onclick={disconnectSpotify}
        disabled={$spotifyLoading}
      >
        {$spotifyLoading ? 'Disconnecting...' : 'Disconnect'}
      </button>
    {:else}
      <button
        class="connect-button"
        onclick={connectSpotify}
        disabled={$spotifyLoading}
      >
        {$spotifyLoading ? 'Connecting...' : 'Connect Spotify'}
      </button>
    {/if}
  </div>
</div>

<style>
  .oauth-connect {
    display: flex;
    flex-direction: column;
    gap: var(--space-4);
  }

  .status {
    display: flex;
    align-items: center;
    gap: var(--space-3);
  }

  .status-indicator {
    width: 12px;
    height: 12px;
    border-radius: 50%;
    background: var(--text-muted);
    transition: all var(--duration-normal) var(--ease-water);
  }

  .status-indicator.connected {
    background: var(--glow-teal);
    box-shadow: 0 0 8px var(--glow-teal);
  }

  .status-text {
    font-size: var(--text-sm);
    color: var(--text-secondary);
  }

  .error {
    color: var(--glow-coral);
    font-size: var(--text-sm);
  }

  .actions {
    display: flex;
    gap: var(--space-3);
  }

  .connect-button {
    padding: var(--space-3) var(--space-5);
    background: var(--glow-teal);
    border: none;
    border-radius: var(--radius-md);
    color: var(--void-0);
    font-weight: 500;
    cursor: pointer;
    transition: all var(--duration-normal) var(--ease-water);
  }

  .connect-button:hover:not(:disabled) {
    background: var(--glow-cyan);
    box-shadow: var(--shadow-glow-md) var(--glow-cyan);
  }

  .connect-button:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  .disconnect-button {
    padding: var(--space-3) var(--space-5);
    background: transparent;
    border: 1px solid var(--glow-coral);
    border-radius: var(--radius-md);
    color: var(--glow-coral);
    font-weight: 500;
    cursor: pointer;
    transition: all var(--duration-normal) var(--ease-water);
  }

  .disconnect-button:hover:not(:disabled) {
    background: var(--glow-coral);
    color: var(--void-0);
  }

  .disconnect-button:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }
</style>
