<script lang="ts">
  interface Props {
    role: 'user' | 'assistant';
    content: string;
    timestamp?: string;
  }

  let { role, content, timestamp }: Props = $props();

  let formattedTime = $derived(
    timestamp ? new Date(timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) : ''
  );
</script>

<div class="message {role}">
  <div class="message-header">
    <span class="role-label">{role === 'user' ? 'You' : 'Pool'}</span>
    {#if formattedTime}
      <span class="timestamp">{formattedTime}</span>
    {/if}
  </div>
  <div class="message-content">
    {content}
  </div>
</div>

<style>
  .message {
    padding: var(--space-4);
    border-radius: var(--radius-lg);
    margin-bottom: var(--space-3);
  }

  .message.user {
    background: var(--surface-2);
    border: 1px solid var(--border-subtle);
    margin-left: var(--space-8);
  }

  .message.assistant {
    background: var(--void-3);
    border: 1px solid var(--glow-cyan);
    border-left-width: 3px;
    margin-right: var(--space-8);
  }

  .message-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: var(--space-2);
  }

  .role-label {
    font-size: var(--text-xs);
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
  }

  .message.user .role-label {
    color: var(--text-secondary);
  }

  .message.assistant .role-label {
    color: var(--glow-cyan);
  }

  .timestamp {
    font-size: var(--text-xs);
    color: var(--text-muted);
    font-family: var(--font-mono);
  }

  .message-content {
    font-size: var(--text-sm);
    line-height: var(--leading-relaxed);
    color: var(--text-primary);
    white-space: pre-wrap;
  }
</style>
