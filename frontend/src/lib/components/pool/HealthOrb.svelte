<script lang="ts">
  import type { PoolState } from '$lib/stores/pool';
  import { getHealthColor, getHealthLabel } from '$lib/stores/pool';

  let { state }: { state: PoolState } = $props();

  const healthColor = $derived(getHealthColor(state.health));
  const healthLabel = $derived(getHealthLabel(state.health));
</script>

<div class="health-orb-container">
  <div
    class="health-orb"
    class:thriving={state.health === 'thriving'}
    class:stressed={state.health === 'stressed'}
    class:traumatized={state.health === 'traumatized'}
    class:dissociated={state.health === 'dissociated'}
    style="--health-color: {healthColor}"
  >
    <div class="orb-inner">
      <div class="orb-core"></div>
      <div class="orb-glow"></div>
      <div class="orb-pulse"></div>
    </div>
  </div>

  <div class="health-info">
    <h2 class="health-label" style="color: {healthColor}">{healthLabel}</h2>
    <p class="matter-count mono">
      <span class="count-value">{state.matter_count}</span>
      <span class="count-label">matter entries</span>
    </p>
    {#if state.snapshot_date}
      <p class="snapshot-date muted mono">
        Observed {state.snapshot_date}
      </p>
    {/if}
  </div>
</div>

<style>
  .health-orb-container {
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
  }

  .health-orb {
    position: relative;
    width: 200px;
    height: 200px;
    margin-bottom: var(--space-6);
  }

  .orb-inner {
    position: absolute;
    inset: 0;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .orb-core {
    width: 80px;
    height: 80px;
    border-radius: 50%;
    background: radial-gradient(
      circle at 30% 30%,
      var(--health-color),
      color-mix(in srgb, var(--health-color) 50%, var(--void-0))
    );
    box-shadow: var(--shadow-glow-lg) var(--health-color);
  }

  .orb-glow {
    position: absolute;
    width: 120px;
    height: 120px;
    border-radius: 50%;
    background: radial-gradient(
      circle,
      color-mix(in srgb, var(--health-color) 20%, transparent),
      transparent 70%
    );
    animation: breathe var(--duration-breath) var(--ease-water) infinite;
  }

  .orb-pulse {
    position: absolute;
    width: 160px;
    height: 160px;
    border-radius: 50%;
    border: 1px solid var(--health-color);
    opacity: 0.3;
    animation: pulse-expand var(--duration-pulse) var(--ease-out) infinite;
  }

  @keyframes pulse-expand {
    0% {
      transform: scale(0.8);
      opacity: 0.5;
    }
    100% {
      transform: scale(1.2);
      opacity: 0;
    }
  }

  .health-orb.thriving .orb-core {
    animation: thriving-pulse 3s var(--ease-water) infinite;
  }

  .health-orb.stressed .orb-core {
    animation: stressed-flicker 2s var(--ease-water) infinite;
  }

  .health-orb.traumatized .orb-core {
    animation: traumatized-beat 1.5s var(--ease-water) infinite;
  }

  .health-orb.dissociated .orb-core {
    opacity: 0.5;
  }

  @keyframes thriving-pulse {
    0%, 100% { transform: scale(1); }
    50% { transform: scale(1.05); }
  }

  @keyframes stressed-flicker {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.8; }
  }

  @keyframes traumatized-beat {
    0%, 100% { transform: scale(1); }
    25% { transform: scale(1.1); }
    50% { transform: scale(1); }
    75% { transform: scale(1.08); }
  }

  .health-info {
    display: flex;
    flex-direction: column;
    gap: var(--space-2);
  }

  .health-label {
    font-size: var(--text-2xl);
    font-weight: 400;
    letter-spacing: var(--tracking-wide);
    text-transform: uppercase;
  }

  .matter-count {
    font-size: var(--text-sm);
    color: var(--text-secondary);
  }

  .count-value {
    color: var(--text-primary);
    font-size: var(--text-lg);
  }

  .snapshot-date {
    font-size: var(--text-xs);
  }
</style>
