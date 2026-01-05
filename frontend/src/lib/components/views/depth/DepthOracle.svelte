<script lang="ts">
	import { onMount } from 'svelte';

	let {
		query = $bindable(''),
		onclose
	}: {
		query?: string;
		onclose: () => void;
	} = $props();

	let inputElement: HTMLInputElement;
	let isQuerying = $state(false);
	let response = $state('');

	async function handleSubmit() {
		if (!query.trim() || isQuerying) return;

		isQuerying = true;

		try {
			// Call oracle API
			const res = await fetch('http://localhost:8000/api/chat', {
				method: 'POST',
				headers: { 'Content-Type': 'application/json' },
				body: JSON.stringify({ message: query, mode: 'pattern' })
			});

			if (res.ok) {
				const data = await res.json();
				response = data.response || 'The pool is silent...';
			} else {
				response = 'The depths are unreachable...';
			}
		} catch {
			response = 'Connection to the pool lost...';
		} finally {
			isQuerying = false;
		}
	}

	function handleKeydown(e: KeyboardEvent) {
		if (e.key === 'Enter' && !e.shiftKey) {
			e.preventDefault();
			handleSubmit();
		}
		if (e.key === 'Escape') {
			onclose();
		}
	}

	onMount(() => {
		inputElement?.focus();
	});
</script>

<div class="depth-oracle">
	<div class="oracle-backdrop" onclick={onclose} role="button" tabindex="-1"></div>

	<div class="oracle-panel">
		<div class="oracle-header">
			<span class="oracle-title">ask the pool</span>
			<button class="close-btn" onclick={onclose}>esc</button>
		</div>

		<div class="oracle-input-wrapper">
			<span class="prompt-char">/</span>
			<input
				type="text"
				bind:this={inputElement}
				bind:value={query}
				placeholder="what patterns do you see?"
				disabled={isQuerying}
				onkeydown={handleKeydown}
			/>
		</div>

		{#if isQuerying}
			<div class="oracle-status">
				<span class="status-text">consulting the depths</span>
				<span class="status-dots">...</span>
			</div>
		{/if}

		{#if response}
			<div class="oracle-response">
				<div class="response-text">{response}</div>
			</div>
		{/if}

		<div class="oracle-hint">
			enter to ask / esc to close
		</div>
	</div>
</div>

<style>
	.depth-oracle {
		position: fixed;
		inset: 0;
		z-index: 100;
		display: flex;
		align-items: center;
		justify-content: center;
	}

	.oracle-backdrop {
		position: absolute;
		inset: 0;
		background: rgba(0, 0, 0, 0.7);
		backdrop-filter: blur(4px);
	}

	.oracle-panel {
		position: relative;
		width: min(600px, 90vw);
		background: rgba(10, 10, 10, 0.95);
		border: 1px solid var(--border-visible);
		border-radius: var(--radius-lg);
		padding: var(--space-6);
		animation: oracle-enter var(--duration-normal) var(--ease-out);
	}

	@keyframes oracle-enter {
		from {
			opacity: 0;
			transform: scale(0.95) translateY(10px);
		}
		to {
			opacity: 1;
			transform: scale(1) translateY(0);
		}
	}

	.oracle-header {
		display: flex;
		justify-content: space-between;
		align-items: center;
		margin-bottom: var(--space-4);
	}

	.oracle-title {
		font-family: var(--font-mono);
		font-size: var(--text-sm);
		color: var(--text-secondary);
		text-transform: uppercase;
		letter-spacing: var(--tracking-wide);
	}

	.close-btn {
		background: var(--surface-1);
		border: 1px solid var(--border-subtle);
		border-radius: var(--radius-sm);
		padding: var(--space-1) var(--space-2);
		font-family: var(--font-mono);
		font-size: var(--text-xs);
		color: var(--text-muted);
		cursor: pointer;
	}

	.close-btn:hover {
		background: var(--surface-2);
		color: var(--text-secondary);
	}

	.oracle-input-wrapper {
		display: flex;
		align-items: center;
		gap: var(--space-2);
		background: var(--surface-1);
		border: 1px solid var(--border-subtle);
		border-radius: var(--radius-md);
		padding: var(--space-3);
	}

	.prompt-char {
		font-family: var(--font-mono);
		font-size: var(--text-lg);
		color: var(--glow-cyan);
	}

	.oracle-input-wrapper input {
		flex: 1;
		background: none;
		border: none;
		font-family: var(--font-mono);
		font-size: var(--text-base);
		color: var(--text-primary);
		outline: none;
	}

	.oracle-input-wrapper input::placeholder {
		color: var(--text-ghost);
	}

	.oracle-input-wrapper input:disabled {
		opacity: 0.5;
	}

	.oracle-status {
		margin-top: var(--space-4);
		text-align: center;
	}

	.status-text {
		font-family: var(--font-mono);
		font-size: var(--text-sm);
		color: var(--glow-cyan);
	}

	.status-dots {
		animation: dots 1.5s steps(4) infinite;
	}

	@keyframes dots {
		0% { content: ''; }
		25% { content: '.'; }
		50% { content: '..'; }
		75% { content: '...'; }
	}

	.oracle-response {
		margin-top: var(--space-4);
		padding: var(--space-4);
		background: var(--surface-1);
		border-radius: var(--radius-md);
		animation: response-enter var(--duration-slow) var(--ease-out);
	}

	@keyframes response-enter {
		from {
			opacity: 0;
			max-height: 0;
		}
		to {
			opacity: 1;
			max-height: 500px;
		}
	}

	.response-text {
		font-family: var(--font-mono);
		font-size: var(--text-sm);
		color: var(--text-primary);
		line-height: var(--leading-relaxed);
		white-space: pre-wrap;
	}

	.oracle-hint {
		margin-top: var(--space-4);
		text-align: center;
		font-family: var(--font-mono);
		font-size: var(--text-xs);
		color: var(--text-ghost);
	}
</style>
