<script lang="ts">
  import { getAutocompleteSuggestions, type AutocompleteSuggestion } from '$lib/stores/chat';

  interface Props {
    disabled?: boolean;
    placeholder?: string;
    onsubmit: (message: string) => void;
  }

  let { disabled = false, placeholder = 'Ask about your memories...', onsubmit }: Props = $props();

  let inputValue = $state('');
  let textareaEl: HTMLTextAreaElement;
  let showSuggestions = $state(false);
  let suggestions = $state<AutocompleteSuggestion[]>([]);
  let selectedIndex = $state(0);

  function handleSubmit() {
    if (inputValue.trim() && !disabled) {
      onsubmit(inputValue.trim());
      inputValue = '';
      showSuggestions = false;
      if (textareaEl) {
        textareaEl.style.height = 'auto';
      }
    }
  }

  function handleKeydown(event: KeyboardEvent) {
    // Handle suggestion navigation
    if (showSuggestions && suggestions.length > 0) {
      if (event.key === 'ArrowDown') {
        event.preventDefault();
        selectedIndex = (selectedIndex + 1) % suggestions.length;
        return;
      }
      if (event.key === 'ArrowUp') {
        event.preventDefault();
        selectedIndex = (selectedIndex - 1 + suggestions.length) % suggestions.length;
        return;
      }
      if (event.key === 'Tab') {
        event.preventDefault();
        selectSuggestion(suggestions[selectedIndex]);
        return;
      }
      if (event.key === 'Enter' && !event.shiftKey) {
        // If we have a selected suggestion that's a complete match, apply it
        if (suggestions[selectedIndex]) {
          event.preventDefault();
          selectSuggestion(suggestions[selectedIndex]);
          return;
        }
      }
      if (event.key === 'Escape') {
        showSuggestions = false;
        return;
      }
    }

    // Normal submit on Enter (when no suggestions or Shift+Enter for newline)
    if (event.key === 'Enter' && !event.shiftKey && !showSuggestions) {
      event.preventDefault();
      handleSubmit();
    }
  }

  function handleInput() {
    autoResize();
    updateSuggestions();
  }

  function autoResize() {
    if (textareaEl) {
      textareaEl.style.height = 'auto';
      textareaEl.style.height = Math.min(textareaEl.scrollHeight, 200) + 'px';
    }
  }

  function updateSuggestions() {
    suggestions = getAutocompleteSuggestions(inputValue);
    showSuggestions = suggestions.length > 0;
    selectedIndex = 0;
  }

  function selectSuggestion(suggestion: AutocompleteSuggestion) {
    if (suggestion.type === 'command') {
      // Replace entire input with command
      inputValue = suggestion.value + ' ';
    } else {
      // For mentions, replace from the last @ to the end
      const atIndex = inputValue.lastIndexOf('@');
      if (atIndex !== -1) {
        inputValue = inputValue.slice(0, atIndex) + suggestion.value + ' ';
      } else {
        inputValue = suggestion.value + ' ';
      }
    }
    showSuggestions = false;
    textareaEl?.focus();
  }

  function handleBlur() {
    // Delay hiding to allow click on suggestion
    setTimeout(() => {
      showSuggestions = false;
    }, 200);
  }
</script>

<div class="chat-input-wrapper">
  {#if showSuggestions && suggestions.length > 0}
    <div class="suggestions-dropdown">
      {#each suggestions as suggestion, i}
        <button
          type="button"
          class="suggestion-item"
          class:selected={i === selectedIndex}
          class:command={suggestion.type === 'command'}
          class:mention={suggestion.type === 'mention'}
          onmousedown={() => selectSuggestion(suggestion)}
        >
          <span class="suggestion-value">{suggestion.display}</span>
          <span class="suggestion-desc">{suggestion.description}</span>
        </button>
      {/each}
      <div class="suggestion-hint">
        Tab to select, Enter to apply
      </div>
    </div>
  {/if}

  <form class="chat-input-form" onsubmit={(e) => { e.preventDefault(); handleSubmit(); }}>
    <textarea
      bind:this={textareaEl}
      bind:value={inputValue}
      onkeydown={handleKeydown}
      oninput={handleInput}
      onblur={handleBlur}
      onfocus={updateSuggestions}
      {placeholder}
      {disabled}
      rows="1"
      class="chat-textarea"
    ></textarea>
    <button type="submit" class="send-button" disabled={disabled || !inputValue.trim()}>
      Send
    </button>
  </form>
</div>

<style>
  .chat-input-wrapper {
    position: relative;
  }

  .suggestions-dropdown {
    position: absolute;
    bottom: 100%;
    left: 0;
    right: 0;
    background: var(--void-1);
    border: 1px solid var(--border-visible);
    border-radius: var(--radius-md);
    margin-bottom: var(--space-2);
    overflow: hidden;
    z-index: 10;
    max-height: 300px;
    overflow-y: auto;
  }

  .suggestion-item {
    display: flex;
    align-items: center;
    gap: var(--space-3);
    width: 100%;
    padding: var(--space-2) var(--space-3);
    background: transparent;
    border: none;
    cursor: pointer;
    text-align: left;
    transition: background var(--duration-fast) var(--ease-water);
    color: var(--text-primary);
  }

  .suggestion-item:hover,
  .suggestion-item.selected {
    background: var(--surface-2);
  }

  .suggestion-item.command .suggestion-value {
    color: var(--glow-violet);
  }

  .suggestion-item.mention .suggestion-value {
    color: var(--glow-teal);
  }

  .suggestion-value {
    font-family: var(--font-mono);
    font-size: var(--text-sm);
    flex-shrink: 0;
    min-width: 120px;
  }

  .suggestion-desc {
    font-size: var(--text-xs);
    color: var(--text-muted);
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .suggestion-hint {
    padding: var(--space-1) var(--space-3);
    font-size: var(--text-xs);
    color: var(--text-ghost);
    background: var(--void-2);
    border-top: 1px solid var(--border-subtle);
  }

  .chat-input-form {
    display: flex;
    gap: var(--space-3);
    padding: var(--space-4);
    background: var(--void-2);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-lg);
  }

  .chat-textarea {
    flex: 1;
    resize: none;
    border: none;
    background: transparent;
    color: var(--text-primary);
    font-size: var(--text-sm);
    font-family: var(--font-sans);
    line-height: var(--leading-normal);
    padding: var(--space-2);
    min-height: 40px;
    max-height: 200px;
  }

  .chat-textarea:focus {
    outline: none;
  }

  .chat-textarea::placeholder {
    color: var(--text-ghost);
  }

  .chat-textarea:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  .send-button {
    padding: var(--space-2) var(--space-4);
    background: var(--glow-cyan);
    border: none;
    border-radius: var(--radius-md);
    color: var(--void-0);
    font-size: var(--text-sm);
    font-weight: 500;
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
    align-self: flex-end;
  }

  .send-button:hover:not(:disabled) {
    background: var(--glow-teal);
    transform: translateY(-1px);
  }

  .send-button:disabled {
    opacity: 0.4;
    cursor: not-allowed;
  }
</style>
