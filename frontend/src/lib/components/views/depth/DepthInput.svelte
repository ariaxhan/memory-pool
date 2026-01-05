<script lang="ts">
	let {
		onfeed
	}: {
		onfeed: (text: string) => void;
	} = $props();

	let inputText = $state('');
	let isFocused = $state(false);
	let inputElement: HTMLInputElement;

	function handleKeydown(e: KeyboardEvent) {
		if (e.key === 'Enter' && inputText.trim()) {
			onfeed(inputText.trim());
			inputText = '';
		}
		if (e.key === 'Escape') {
			inputText = '';
			inputElement?.blur();
		}
	}

	function handleGlobalKeydown(e: KeyboardEvent) {
		// Focus input on any alphanumeric key when not already focused
		if (
			!isFocused &&
			e.key.length === 1 &&
			!e.ctrlKey &&
			!e.metaKey &&
			!e.altKey &&
			e.key !== '/' &&
			!['w', 'a', 's', 'd'].includes(e.key.toLowerCase())
		) {
			e.preventDefault();
			inputElement?.focus();
			inputText = e.key;
		}
	}
</script>

<svelte:window onkeydown={handleGlobalKeydown} />

<div class="depth-input" class:focused={isFocused} class:has-text={inputText.length > 0}>
	<div class="input-glow"></div>
	<input
		type="text"
		bind:this={inputElement}
		bind:value={inputText}
		placeholder="type to feed the pool..."
		onfocus={() => isFocused = true}
		onblur={() => isFocused = false}
		onkeydown={handleKeydown}
	/>
	{#if inputText.length > 0}
		<span class="char-count">{inputText.length}</span>
	{/if}
</div>

<style>
	.depth-input {
		position: fixed;
		bottom: var(--space-6);
		left: 50%;
		transform: translateX(-50%) translateY(60px);
		width: min(500px, 80vw);
		z-index: 60;
		transition: transform var(--duration-normal) var(--ease-water);
	}

	.depth-input.focused,
	.depth-input.has-text {
		transform: translateX(-50%) translateY(0);
	}

	.input-glow {
		position: absolute;
		inset: -20px;
		background: radial-gradient(
			ellipse at center,
			rgba(92, 207, 230, 0.1) 0%,
			transparent 70%
		);
		opacity: 0;
		transition: opacity var(--duration-normal) var(--ease-water);
		pointer-events: none;
	}

	.depth-input.focused .input-glow {
		opacity: 1;
	}

	input {
		width: 100%;
		background: rgba(10, 10, 10, 0.9);
		border: 1px solid var(--border-subtle);
		border-radius: var(--radius-md);
		padding: var(--space-3) var(--space-4);
		font-family: var(--font-mono);
		font-size: var(--text-base);
		color: var(--text-primary);
		outline: none;
		transition: all var(--duration-fast) var(--ease-water);
	}

	input::placeholder {
		color: var(--text-ghost);
	}

	input:focus {
		border-color: var(--glow-cyan);
		box-shadow: 0 0 20px -5px var(--glow-cyan);
	}

	.char-count {
		position: absolute;
		right: var(--space-3);
		top: 50%;
		transform: translateY(-50%);
		font-family: var(--font-mono);
		font-size: var(--text-xs);
		color: var(--text-muted);
	}
</style>
