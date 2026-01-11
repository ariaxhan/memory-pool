<script lang="ts">
  import {
    agentState,
    agentQuery,
    clearAgent,
    setPreset,
    formatAgentMessage,
    getMessageType
  } from '$lib/stores/agent';
  import { TOOL_PRESETS, type ToolPreset } from '$lib/types/agent';

  let prompt = $state('');
  let messagesContainer: HTMLDivElement;

  const presetKeys = Object.keys(TOOL_PRESETS) as ToolPreset[];

  async function handleSubmit(e: Event) {
    e.preventDefault();
    if (!prompt.trim() || $agentState.loading) return;

    const query = prompt.trim();
    prompt = '';

    await agentQuery(query);

    // Scroll to bottom after messages update
    setTimeout(() => {
      if (messagesContainer) {
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
      }
    }, 100);
  }

  function handleKeyDown(e: KeyboardEvent) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  }

  $effect(() => {
    // Auto-scroll on new messages
    if ($agentState.messages.length && messagesContainer) {
      messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }
  });
</script>

<div class="agent-panel">
  <header class="agent-header">
    <h2>Claude Agent</h2>
    <div class="preset-selector">
      {#each presetKeys as preset}
        <button
          class="preset-btn"
          class:active={$agentState.currentPreset === preset}
          onclick={() => setPreset(preset)}
          title={TOOL_PRESETS[preset].description}
        >
          {TOOL_PRESETS[preset].label}
        </button>
      {/each}
    </div>
    <button class="clear-btn" onclick={clearAgent} disabled={$agentState.loading}>
      Clear
    </button>
  </header>

  <div class="messages" bind:this={messagesContainer}>
    {#if $agentState.messages.length === 0}
      <div class="empty-state">
        <p>Ask the agent to analyze your memories, find patterns, or perform complex tasks.</p>
        <p class="hint">Current mode: {TOOL_PRESETS[$agentState.currentPreset].description}</p>
      </div>
    {:else}
      {#each $agentState.messages as message, i}
        {@const msgType = getMessageType(message)}
        <div class="message {msgType}">
          {#if msgType === 'tool' && (message.type === 'tool_call' || message.type === 'tool_result')}
            <span class="tool-badge">{message.tool_name}</span>
          {/if}
          <div class="message-content">
            {formatAgentMessage(message)}
          </div>
        </div>
      {/each}
    {/if}

    {#if $agentState.streaming}
      <div class="message system">
        <div class="typing-indicator">
          <span></span><span></span><span></span>
        </div>
      </div>
    {/if}
  </div>

  {#if $agentState.error}
    <div class="error-banner">
      {$agentState.error}
    </div>
  {/if}

  <form class="input-form" onsubmit={handleSubmit}>
    <textarea
      bind:value={prompt}
      placeholder="Ask the agent..."
      disabled={$agentState.loading}
      onkeydown={handleKeyDown}
      rows="2"
    ></textarea>
    <button type="submit" disabled={$agentState.loading || !prompt.trim()}>
      {$agentState.loading ? 'Working...' : 'Send'}
    </button>
  </form>
</div>

<style>
  .agent-panel {
    display: flex;
    flex-direction: column;
    height: 100%;
    background: var(--void-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--space-2);
    overflow: hidden;
  }

  .agent-header {
    display: flex;
    align-items: center;
    gap: var(--space-4);
    padding: var(--space-3) var(--space-4);
    background: var(--void-0);
    border-bottom: 1px solid var(--border-subtle);
  }

  .agent-header h2 {
    margin: 0;
    font-size: 1rem;
    color: var(--text-primary);
    flex-shrink: 0;
  }

  .preset-selector {
    display: flex;
    gap: var(--space-1);
    flex: 1;
  }

  .preset-btn {
    background: var(--surface-1);
    color: var(--text-secondary);
    border: 1px solid var(--border-subtle);
    padding: var(--space-1) var(--space-2);
    border-radius: var(--space-1);
    font-size: 0.75rem;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .preset-btn:hover {
    background: var(--surface-2);
    color: var(--text-primary);
  }

  .preset-btn.active {
    background: var(--glow-amber);
    color: var(--void-0);
    border-color: var(--glow-amber);
  }

  .clear-btn {
    background: transparent;
    color: var(--text-muted);
    border: 1px solid var(--border-subtle);
    padding: var(--space-1) var(--space-2);
    border-radius: var(--space-1);
    font-size: 0.75rem;
    cursor: pointer;
  }

  .clear-btn:hover:not(:disabled) {
    color: var(--glow-coral);
    border-color: var(--glow-coral);
  }

  .clear-btn:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  .messages {
    flex: 1;
    overflow-y: auto;
    padding: var(--space-4);
    display: flex;
    flex-direction: column;
    gap: var(--space-3);
  }

  .empty-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    height: 100%;
    color: var(--text-muted);
    text-align: center;
    padding: var(--space-8);
  }

  .empty-state p {
    margin: 0;
  }

  .empty-state .hint {
    margin-top: var(--space-2);
    font-size: 0.875rem;
    color: var(--text-ghost);
  }

  .message {
    padding: var(--space-3);
    border-radius: var(--space-2);
    max-width: 85%;
  }

  .message.user {
    background: var(--surface-2);
    color: var(--text-primary);
    align-self: flex-end;
    border: 1px solid var(--border-subtle);
  }

  .message.assistant {
    background: var(--void-2);
    color: var(--text-primary);
    align-self: flex-start;
    border: 1px solid rgba(0, 188, 212, 0.3);
  }

  .message.tool {
    background: var(--void-0);
    color: var(--text-secondary);
    align-self: flex-start;
    font-size: 0.875rem;
    border: 1px solid rgba(138, 43, 226, 0.3);
  }

  .message.error {
    background: rgba(255, 100, 100, 0.1);
    color: var(--glow-coral);
    align-self: center;
    border: 1px solid var(--glow-coral);
  }

  .message.system {
    background: transparent;
    color: var(--text-ghost);
    align-self: center;
    font-size: 0.75rem;
  }

  .tool-badge {
    display: inline-block;
    background: var(--glow-violet);
    color: var(--void-0);
    padding: var(--space-1) var(--space-2);
    border-radius: var(--space-1);
    font-size: 0.625rem;
    text-transform: uppercase;
    margin-bottom: var(--space-2);
  }

  .message-content {
    white-space: pre-wrap;
    word-break: break-word;
    line-height: 1.5;
  }

  .typing-indicator {
    display: flex;
    gap: 4px;
  }

  .typing-indicator span {
    width: 6px;
    height: 6px;
    background: var(--glow-cyan);
    border-radius: 50%;
    animation: bounce 1.4s infinite ease-in-out both;
  }

  .typing-indicator span:nth-child(1) { animation-delay: -0.32s; }
  .typing-indicator span:nth-child(2) { animation-delay: -0.16s; }

  @keyframes bounce {
    0%, 80%, 100% { transform: scale(0); }
    40% { transform: scale(1); }
  }

  .error-banner {
    background: rgba(255, 100, 100, 0.1);
    color: var(--glow-coral);
    padding: var(--space-2) var(--space-4);
    font-size: 0.875rem;
    border-top: 1px solid var(--glow-coral);
  }

  .input-form {
    display: flex;
    gap: var(--space-2);
    padding: var(--space-3) var(--space-4);
    background: var(--void-0);
    border-top: 1px solid var(--border-subtle);
  }

  .input-form textarea {
    flex: 1;
    background: var(--surface-1);
    color: var(--text-primary);
    border: 1px solid var(--border-subtle);
    border-radius: var(--space-2);
    padding: var(--space-2) var(--space-3);
    font-family: inherit;
    font-size: 0.875rem;
    resize: none;
    outline: none;
  }

  .input-form textarea:focus {
    border-color: var(--glow-cyan);
  }

  .input-form textarea::placeholder {
    color: var(--text-ghost);
  }

  .input-form button {
    background: var(--glow-cyan);
    color: var(--void-0);
    border: none;
    padding: var(--space-2) var(--space-4);
    border-radius: var(--space-2);
    font-weight: 500;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .input-form button:hover:not(:disabled) {
    background: var(--glow-teal);
  }

  .input-form button:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }
</style>
