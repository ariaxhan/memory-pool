<script lang="ts">
  import { onMount } from 'svelte';
  import ChatMessage from '$lib/components/chat/ChatMessage.svelte';
  import ChatInput from '$lib/components/chat/ChatInput.svelte';
  import GuidedPrompts from '$lib/components/chat/GuidedPrompts.svelte';
  import {
    chatMessages,
    chatLoading,
    chatError,
    chatAvailable,
    guidedPrompts,
    lastContext,
    checkChatStatus,
    loadGuidedPrompts,
    sendMessage,
    runGuidedPrompt,
    clearChat
  } from '$lib/stores/chat';

  let messagesContainer: HTMLDivElement;

  onMount(async () => {
    await checkChatStatus();
    await loadGuidedPrompts();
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
</script>

<svelte:head>
  <title>Chat | Synthesis Pool</title>
</svelte:head>

<div class="chat-page">
  <header class="page-header">
    <div class="header-content">
      <h1>Memory Companion</h1>
      <p class="subtitle">Converse with your memories</p>
    </div>
    <div class="header-actions">
      {#if $chatMessages.length > 0}
        <button class="clear-btn" onclick={clearChat}>Clear Chat</button>
      {/if}
    </div>
  </header>

  {#if !$chatAvailable}
    <div class="status-banner error">
      <span class="status-icon">!</span>
      <span>Chat unavailable. Start Ollama with: <code>ollama serve</code></span>
    </div>
  {/if}

  <div class="chat-layout">
    <main class="chat-main">
      <div class="messages-container" bind:this={messagesContainer}>
        {#if $chatMessages.length === 0}
          <div class="empty-state">
            <div class="empty-icon">~</div>
            <h2>Start a conversation</h2>
            <p>
              Ask questions about your memories, explore patterns, or use
              guided prompts to dive deeper into your experiences.
            </p>
          </div>
        {:else}
          {#each $chatMessages as message}
            <ChatMessage
              role={message.role}
              content={message.content}
              timestamp={message.timestamp}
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
          placeholder={$chatAvailable ? 'Ask about your memories...' : 'Chat unavailable'}
          onsubmit={handleSend}
        />

        {#if $lastContext}
          <div class="context-info">
            <span>Context: {$lastContext.memory_count} memories, {$lastContext.synthesis_count} syntheses</span>
            <span class="context-health">Pool: {$lastContext.pool_health}</span>
          </div>
        {/if}
      </div>
    </main>

    <aside class="chat-sidebar">
      <GuidedPrompts
        prompts={$guidedPrompts}
        loading={$chatLoading}
        onselect={handleGuidedPrompt}
      />
    </aside>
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
    grid-template-columns: 1fr 300px;
    gap: var(--space-4);
    flex: 1;
    min-height: 0;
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

  .empty-state p {
    font-size: var(--text-sm);
    max-width: 400px;
    margin: 0;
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

  .chat-sidebar {
    min-height: 0;
    overflow-y: auto;
  }

  @media (max-width: 900px) {
    .chat-layout {
      grid-template-columns: 1fr;
      grid-template-rows: 1fr auto;
    }

    .chat-sidebar {
      max-height: 200px;
    }
  }
</style>
