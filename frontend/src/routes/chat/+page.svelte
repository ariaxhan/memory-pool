<script lang="ts">
  import { onMount } from 'svelte';
  import ChatMessage from '$lib/components/chat/ChatMessage.svelte';
  import ChatInput from '$lib/components/chat/ChatInput.svelte';
  import GuidedPrompts from '$lib/components/chat/GuidedPrompts.svelte';
  import ContextPanel from '$lib/components/chat/ContextPanel.svelte';
  import AgentPanel from '$lib/components/agent/AgentPanel.svelte';
  import {
    chatMessages,
    chatLoading,
    chatError,
    chatAvailable,
    guidedPrompts,
    lastContext,
    sessionFocus,
    showContextPanel,
    checkChatStatus,
    loadGuidedPrompts,
    loadSlashCommands,
    loadContextData,
    sendMessage,
    runGuidedPrompt,
    clearChat,
    toggleContextPanel,
    formatContextInfo
  } from '$lib/stores/chat';

  type ChatMode = 'ollama' | 'claude';
  let chatMode = $state<ChatMode>('ollama');

  let messagesContainer: HTMLDivElement;

  onMount(async () => {
    await Promise.all([
      checkChatStatus(),
      loadGuidedPrompts(),
      loadSlashCommands(),
      loadContextData()
    ]);
  });

  // Auto-scroll to bottom when new messages arrive
  $effect(() => {
    if ($chatMessages.length > 0 && messagesContainer) {
      messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }
  });

  function handleSend(message: string) {
    sendMessage(message);
  }

  function handleGuidedPrompt(promptKey: string, params: Record<string, string>) {
    runGuidedPrompt(promptKey, params);
  }

  let contextDisplay = $derived(formatContextInfo($lastContext));
</script>

<svelte:head>
  <title>Chat | Synthesis Pool</title>
</svelte:head>

<div class="chat-page">
  <header class="page-header">
    <div class="header-content">
      <h1>Memory Companion</h1>
      <p class="subtitle">
        {#if chatMode === 'ollama'}
          Converse with your memories - type / for commands, @ for context
        {:else}
          Claude Agent - full agentic capabilities with file and system access
        {/if}
      </p>
    </div>
    <div class="header-actions">
      <div class="mode-toggle">
        <button
          class="mode-btn"
          class:active={chatMode === 'ollama'}
          onclick={() => chatMode = 'ollama'}
        >
          Ollama
        </button>
        <button
          class="mode-btn"
          class:active={chatMode === 'claude'}
          onclick={() => chatMode = 'claude'}
        >
          Claude Agent
        </button>
      </div>
      {#if $sessionFocus && Object.keys($sessionFocus).length > 0}
        <span class="focus-badge">
          Focus: {Object.entries($sessionFocus).map(([k, v]) => `${k}:${v}`).join(', ')}
        </span>
      {/if}
      {#if $lastContext}
        <button
          class="context-toggle"
          class:active={$showContextPanel}
          onclick={toggleContextPanel}
          title="Show context details"
        >
          {$showContextPanel ? 'Hide' : 'Show'} Context
        </button>
      {/if}
      {#if $chatMessages.length > 0}
        <button class="clear-btn" onclick={clearChat}>Clear</button>
      {/if}
    </div>
  </header>

  {#if !$chatAvailable}
    <div class="status-banner error">
      <span class="status-icon">!</span>
      <span>Chat unavailable. Start Ollama with: <code>ollama serve</code></span>
    </div>
  {/if}

  <div class="chat-layout" class:with-context={$showContextPanel} class:agent-mode={chatMode === 'claude'}>
    {#if chatMode === 'claude'}
      <main class="chat-main agent-container">
        <AgentPanel />
      </main>
    {:else}
      <main class="chat-main">
        <div class="messages-container" bind:this={messagesContainer}>
          {#if $chatMessages.length === 0}
            <div class="empty-state">
              <div class="empty-icon">~</div>
              <h2>Start a conversation</h2>
              <p>
                Ask questions about your memories, explore patterns, or use
                commands and mentions to control context.
              </p>
              <div class="quick-commands">
                <p class="commands-title">Try these:</p>
                <div class="command-chips">
                  <button class="command-chip" onclick={() => handleSend('/help')}>/help</button>
                  <button class="command-chip" onclick={() => handleSend('/stats')}>/stats</button>
                  <button class="command-chip" onclick={() => handleSend('/recent 5')}>/recent</button>
                  <button class="command-chip" onclick={() => handleSend('/people')}>/people</button>
                </div>
                <div class="mention-examples">
                  <p class="commands-hint">@ mentions attach context to your message:</p>
                  <code>@person:name</code>
                  <code>@layer:relational</code>
                  <code>@toxic</code>
                  <code>@recent</code>
                </div>
              </div>
            </div>
          {:else}
            {#each $chatMessages as message}
              <ChatMessage
                role={message.role}
                content={message.content}
                timestamp={message.timestamp}
                type={message.type}
              />
            {/each}
          {/if}

          {#if $chatLoading}
            <div class="loading-indicator">
              <span class="loading-dot"></span>
              <span class="loading-dot"></span>
              <span class="loading-dot"></span>
            </div>
          {/if}

          {#if $chatError}
            <div class="error-message">
              {$chatError}
            </div>
          {/if}
        </div>

        <div class="input-area">
          <ChatInput
            disabled={$chatLoading || !$chatAvailable}
            placeholder={$chatAvailable ? 'Type / for commands, @ for context mentions...' : 'Chat unavailable'}
            onsubmit={handleSend}
          />

          {#if contextDisplay}
            <div class="context-info">
              <span>Context: {contextDisplay}</span>
              <span class="context-health">Pool: {$lastContext?.pool_health || 'unknown'}</span>
            </div>
          {/if}
        </div>
      </main>
    {/if}

    {#if $showContextPanel}
      <aside class="context-sidebar">
        <ContextPanel
          context={$lastContext}
          isOpen={$showContextPanel}
          onclose={toggleContextPanel}
        />
      </aside>
    {:else}
      <aside class="chat-sidebar">
        <GuidedPrompts
          prompts={$guidedPrompts}
          loading={$chatLoading}
          onselect={handleGuidedPrompt}
        />

        <div class="sidebar-section">
          <h3 class="section-title">Quick Reference</h3>
          <div class="reference-content">
            <div class="ref-group">
              <span class="ref-label">Commands</span>
              <code>/help</code> <code>/stats</code> <code>/search</code>
              <code>/focus</code> <code>/memory</code> <code>/feed</code>
            </div>
            <div class="ref-group">
              <span class="ref-label">Mentions</span>
              <code>@person:</code> <code>@layer:</code> <code>@tag:</code>
              <code>@mm:</code> <code>@toxic</code> <code>@recent</code>
            </div>
          </div>
        </div>
      </aside>
    {/if}
  </div>
</div>

<style>
  .chat-page {
    display: flex;
    flex-direction: column;
    height: calc(100vh - 60px);
    padding: var(--space-6);
    gap: var(--space-4);
  }

  .page-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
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

  .header-actions {
    display: flex;
    gap: var(--space-2);
    align-items: center;
  }

  .focus-badge {
    padding: var(--space-1) var(--space-3);
    background: var(--surface-1);
    border: 1px solid var(--glow-violet);
    border-radius: var(--radius-md);
    color: var(--glow-violet);
    font-size: var(--text-xs);
    font-family: var(--font-mono);
  }

  .context-toggle {
    padding: var(--space-2) var(--space-3);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-secondary);
    font-size: var(--text-sm);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .context-toggle:hover {
    border-color: var(--glow-teal);
    color: var(--glow-teal);
  }

  .context-toggle.active {
    background: var(--glow-teal);
    border-color: var(--glow-teal);
    color: var(--void-0);
  }

  .clear-btn {
    padding: var(--space-2) var(--space-3);
    background: transparent;
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--text-secondary);
    font-size: var(--text-sm);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .clear-btn:hover {
    border-color: var(--glow-coral);
    color: var(--glow-coral);
  }

  .mode-toggle {
    display: flex;
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    overflow: hidden;
  }

  .mode-btn {
    padding: var(--space-2) var(--space-3);
    background: transparent;
    border: none;
    color: var(--text-secondary);
    font-size: var(--text-sm);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .mode-btn:hover {
    color: var(--text-primary);
    background: var(--surface-2);
  }

  .mode-btn.active {
    background: var(--glow-cyan);
    color: var(--void-0);
  }

  .status-banner {
    display: flex;
    align-items: center;
    gap: var(--space-3);
    padding: var(--space-3) var(--space-4);
    border-radius: var(--radius-md);
  }

  .status-banner.error {
    background: rgba(232, 90, 90, 0.1);
    border: 1px solid var(--glow-coral);
    color: var(--glow-coral);
  }

  .status-icon {
    font-weight: bold;
  }

  .status-banner code {
    font-family: var(--font-mono);
    background: var(--surface-2);
    padding: var(--space-1) var(--space-2);
    border-radius: var(--radius-sm);
  }

  .chat-layout {
    display: grid;
    grid-template-columns: 1fr 320px;
    gap: var(--space-4);
    flex: 1;
    min-height: 0;
  }

  .chat-layout.with-context {
    grid-template-columns: 1fr 400px;
  }

  .chat-layout.agent-mode {
    grid-template-columns: 1fr;
  }

  .chat-main.agent-container {
    height: 100%;
  }

  .chat-main {
    display: flex;
    flex-direction: column;
    min-height: 0;
    background: var(--surface-0);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-lg);
    overflow: hidden;
  }

  .messages-container {
    flex: 1;
    overflow-y: auto;
    padding: var(--space-4);
    display: flex;
    flex-direction: column;
  }

  .empty-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    height: 100%;
    text-align: center;
    color: var(--text-muted);
  }

  .empty-icon {
    font-size: var(--text-3xl);
    color: var(--glow-cyan);
    margin-bottom: var(--space-4);
    opacity: 0.5;
  }

  .empty-state h2 {
    font-size: var(--text-lg);
    font-weight: 500;
    color: var(--text-secondary);
    margin: 0 0 var(--space-2) 0;
  }

  .empty-state > p {
    font-size: var(--text-sm);
    max-width: 400px;
    margin: 0;
  }

  .quick-commands {
    margin-top: var(--space-6);
    padding: var(--space-4);
    background: var(--surface-1);
    border-radius: var(--radius-md);
    max-width: 400px;
  }

  .commands-title {
    font-size: var(--text-xs);
    color: var(--text-secondary);
    margin: 0 0 var(--space-2) 0;
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
  }

  .command-chips {
    display: flex;
    gap: var(--space-2);
    flex-wrap: wrap;
    justify-content: center;
    margin-bottom: var(--space-3);
  }

  .command-chip {
    padding: var(--space-1) var(--space-3);
    background: var(--surface-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    color: var(--glow-violet);
    font-family: var(--font-mono);
    font-size: var(--text-xs);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
  }

  .command-chip:hover {
    background: var(--surface-3);
    border-color: var(--glow-violet);
  }

  .mention-examples {
    text-align: center;
  }

  .mention-examples code {
    display: inline-block;
    margin: var(--space-1);
    padding: var(--space-1) var(--space-2);
    background: var(--surface-2);
    border-radius: var(--radius-sm);
    font-family: var(--font-mono);
    font-size: var(--text-xs);
    color: var(--glow-teal);
  }

  .commands-hint {
    font-size: var(--text-xs);
    color: var(--text-ghost);
    margin: var(--space-2) 0;
  }

  .loading-indicator {
    display: flex;
    gap: var(--space-2);
    padding: var(--space-4);
    justify-content: center;
  }

  .loading-dot {
    width: 8px;
    height: 8px;
    background: var(--glow-cyan);
    border-radius: 50%;
    animation: pulse 1.4s infinite ease-in-out both;
  }

  .loading-dot:nth-child(1) { animation-delay: -0.32s; }
  .loading-dot:nth-child(2) { animation-delay: -0.16s; }

  @keyframes pulse {
    0%, 80%, 100% {
      transform: scale(0);
      opacity: 0.5;
    }
    40% {
      transform: scale(1);
      opacity: 1;
    }
  }

  .error-message {
    padding: var(--space-3) var(--space-4);
    background: rgba(232, 90, 90, 0.1);
    border: 1px solid var(--glow-coral);
    border-radius: var(--radius-md);
    color: var(--glow-coral);
    font-size: var(--text-sm);
    margin-top: var(--space-2);
  }

  .input-area {
    padding: var(--space-4);
    border-top: 1px solid var(--border-subtle);
    background: var(--void-2);
  }

  .context-info {
    display: flex;
    justify-content: space-between;
    font-size: var(--text-xs);
    color: var(--text-muted);
    margin-top: var(--space-2);
    padding: 0 var(--space-2);
  }

  .context-health {
    color: var(--glow-teal);
  }

  .chat-sidebar,
  .context-sidebar {
    display: flex;
    flex-direction: column;
    gap: var(--space-4);
    min-height: 0;
    overflow-y: auto;
  }

  .sidebar-section {
    padding: var(--space-4);
    background: var(--surface-1);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-lg);
  }

  .section-title {
    font-size: var(--text-sm);
    font-weight: 500;
    color: var(--text-secondary);
    margin: 0 0 var(--space-3) 0;
    text-transform: uppercase;
    letter-spacing: var(--tracking-wide);
  }

  .reference-content {
    display: flex;
    flex-direction: column;
    gap: var(--space-3);
  }

  .ref-group {
    display: flex;
    flex-wrap: wrap;
    gap: var(--space-1);
    align-items: center;
  }

  .ref-label {
    font-size: var(--text-xs);
    color: var(--text-muted);
    width: 100%;
    margin-bottom: var(--space-1);
  }

  .ref-group code {
    padding: var(--space-1) var(--space-2);
    background: var(--surface-0);
    border-radius: var(--radius-sm);
    font-family: var(--font-mono);
    font-size: var(--text-xs);
    color: var(--glow-violet);
  }

  .ref-group:last-child code {
    color: var(--glow-teal);
  }

  @media (max-width: 1024px) {
    .chat-layout {
      grid-template-columns: 1fr;
      grid-template-rows: 1fr auto;
    }

    .chat-layout.with-context {
      grid-template-columns: 1fr;
    }

    .chat-sidebar,
    .context-sidebar {
      max-height: 250px;
      flex-direction: row;
      gap: var(--space-2);
      overflow-x: auto;
    }

    .sidebar-section {
      min-width: 200px;
      flex-shrink: 0;
    }
  }
</style>
