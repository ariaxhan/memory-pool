<script lang="ts">
  interface Props {
    disabled?: boolean;
    placeholder?: string;
    onsubmit: (message: string) => void;
  }

  let { disabled = false, placeholder = 'Ask about your memories...', onsubmit }: Props = $props();

  let inputValue = $state('');
  let textareaEl: HTMLTextAreaElement;

  function handleSubmit() {
    if (inputValue.trim() && !disabled) {
      onsubmit(inputValue.trim());
      inputValue = '';
      if (textareaEl) {
        textareaEl.style.height = 'auto';
      }
    }
  }

  function handleKeydown(event: KeyboardEvent) {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      handleSubmit();
    }
  }

  function autoResize() {
    if (textareaEl) {
      textareaEl.style.height = 'auto';
      textareaEl.style.height = Math.min(textareaEl.scrollHeight, 200) + 'px';
    }
  }
</script>

<form class="chat-input-form" onsubmit={(e) => { e.preventDefault(); handleSubmit(); }}>
  <textarea
    bind:this={textareaEl}
    bind:value={inputValue}
    onkeydown={handleKeydown}
    oninput={autoResize}
    {placeholder}
    {disabled}
    rows="1"
    class="chat-textarea"
  ></textarea>
  <button type="submit" class="send-button" disabled={disabled || !inputValue.trim()}>
    Send
  </button>
</form>

<style>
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
