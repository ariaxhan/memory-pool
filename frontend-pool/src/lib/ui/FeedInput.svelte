<script lang="ts">
	import { feedMemory } from '$lib/api/loader';
	import { pool } from '$lib/state/pool.svelte';

	let inputText = $state('');
	let isFalling = $state(false);
	let feedStatus = $state<'idle' | 'saving' | 'success' | 'error'>('idle');
	let errorMessage = $state('');

	// Use pool.isFeedActive as source of truth
	const isVisible = $derived(pool.isFeedActive);

	function handleKeydown(e: KeyboardEvent) {
		// Ignore if typing in an input field
		if (e.target instanceof HTMLInputElement || e.target instanceof HTMLTextAreaElement) {
			return;
		}

		// Don't capture keys if oracle is active
		if (pool.isOracleActive) return;

		// '/' triggers oracle, not feed
		if (e.key === '/') return;

		// 'f' key explicitly starts feed mode
		if (e.key === 'f' && !pool.isFeedActive) {
			e.preventDefault();
			pool.isFeedActive = true;
			pool.isOracleActive = false;
			inputText = '';
			return;
		}

		// Any other printable character also starts feed mode (legacy behavior)
		if (e.key.length === 1 && !e.ctrlKey && !e.metaKey && !pool.isFeedActive) {
			pool.isFeedActive = true;
			pool.isOracleActive = false;
			inputText = e.key;
			return;
		}

		if (!pool.isFeedActive) return;

		if (e.key === 'Escape') {
			pool.isFeedActive = false;
			inputText = '';
			feedStatus = 'idle';
			return;
		}

		if (e.key === 'Enter' && inputText.trim()) {
			submitFeed();
			return;
		}

		if (e.key === 'Backspace') {
			inputText = inputText.slice(0, -1);
			if (inputText.length === 0) {
				pool.isFeedActive = false;
			}
			return;
		}

		if (e.key.length === 1) {
			inputText += e.key;
		}
	}

	async function submitFeed() {
		if (!inputText.trim()) return;

		isFalling = true;
		feedStatus = 'saving';

		const result = await feedMemory(inputText.trim());

		if (result.success) {
			feedStatus = 'success';
			setTimeout(() => {
				isFalling = false;
				pool.isFeedActive = false;
				inputText = '';
				feedStatus = 'idle';
			}, 1500);
		} else {
			feedStatus = 'error';
			errorMessage = result.error || 'Failed to save';
			isFalling = false;
			setTimeout(() => {
				feedStatus = 'idle';
				errorMessage = '';
			}, 3000);
		}
	}
</script>

<svelte:window onkeydown={handleKeydown} />

{#if isVisible}
	<div class="feed-input" class:falling={isFalling}>
		<span class="text">{inputText}</span>
		<span class="cursor">|</span>
		{#if feedStatus === 'saving'}
			<span class="status saving">saving...</span>
		{:else if feedStatus === 'success'}
			<span class="status success">saved</span>
		{:else if feedStatus === 'error'}
			<span class="status error">{errorMessage}</span>
		{:else}
			<span class="hint">enter to feed / esc to cancel</span>
		{/if}
	</div>
{/if}

<style>
	.feed-input {
		position: absolute;
		top: 20%;
		left: 50%;
		transform: translateX(-50%);
		text-align: center;
		pointer-events: none;
		z-index: 100;
	}

	.text {
		font-size: 2rem;
		color: rgba(255, 255, 255, 0.9);
		font-family: monospace;
	}

	.cursor {
		font-size: 2rem;
		color: rgba(255, 255, 255, 0.9);
		animation: blink 1s infinite;
	}

	@keyframes blink {
		0%,
		50% {
			opacity: 1;
		}
		51%,
		100% {
			opacity: 0;
		}
	}

	.hint {
		display: block;
		margin-top: 1rem;
		font-size: 0.8rem;
		color: rgba(255, 255, 255, 0.3);
	}

	.status {
		display: block;
		margin-top: 1rem;
		font-size: 0.9rem;
		font-family: monospace;
	}

	.status.saving {
		color: rgba(100, 200, 255, 0.7);
	}

	.status.success {
		color: rgba(100, 255, 150, 0.9);
	}

	.status.error {
		color: rgba(255, 100, 100, 0.9);
	}

	.falling {
		animation: fall 1.5s ease-in forwards;
	}

	@keyframes fall {
		0% {
			top: 20%;
			opacity: 1;
		}
		100% {
			top: 70%;
			opacity: 0;
		}
	}
</style>
