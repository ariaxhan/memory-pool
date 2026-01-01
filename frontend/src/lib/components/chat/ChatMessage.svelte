<script lang="ts">
  interface Props {
    role: 'user' | 'assistant' | 'system';
    content: string;
    timestamp?: string;
    type?: 'chat' | 'command' | 'error' | 'clear';
  }

  let { role, content, timestamp, type = 'chat' }: Props = $props();

  let formattedTime = $derived(
    timestamp ? new Date(timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) : ''
  );

  let roleLabel = $derived(() => {
    if (role === 'user') return 'You';
    if (role === 'system') return 'System';
    return 'Pool';
  });

  let isCommand = $derived(type === 'command' || role === 'system');
</script>

<div class="message {role}" class:command={isCommand} class:error={type === 'error'}>
  <div class="message-header">
    <span class="role-label">{roleLabel()}</span>
    {#if formattedTime}
      <span class="timestamp">{formattedTime}</span>
    {/if}
  </div>
  <div class="message-content" class:mono={isCommand}>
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

  .message.system,
  .message.command {
    background: var(--void-2);
    border: 1px solid var(--glow-violet);
    border-left-width: 3px;
    margin-right: var(--space-4);
    margin-left: var(--space-4);
  }

  .message.error {
    border-color: var(--glow-coral);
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

  .message.system .role-label,
  .message.command .role-label {
    color: var(--glow-violet);
  }

  .message.error .role-label {
    color: var(--glow-coral);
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

  .message-content.mono {
    font-family: var(--font-mono);
    font-size: var(--text-xs);
  }
</style>
