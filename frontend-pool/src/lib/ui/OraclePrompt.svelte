<script lang="ts">
	import { pool } from '$lib/state/pool.svelte';
	import { askOracle } from '$lib/api/loader';

	let question = $state('');
	let selectedMode = $state<'patterns' | 'temporal' | 'relational'>('patterns');
	let queryStatus = $state<'idle' | 'querying' | 'success' | 'error'>('idle');
	let response = $state('');
	let errorMessage = $state('');
	let inputRef: HTMLInputElement;

	// Use pool.isOracleActive as the source of truth
	const isAsking = $derived(pool.isOracleActive);

	function startAsking() {
		pool.isOracleActive = true;
		pool.isFeedActive = false; // Ensure feed is closed
	}

	function handleGlobalKeydown(e: KeyboardEvent) {
		// Don't trigger if already in an input or if feed is active
		if (e.target instanceof HTMLInputElement || e.target instanceof HTMLTextAreaElement) {
			return;
		}
		if (pool.isFeedActive) return;

		// `/` key triggers oracle mode
		if (e.key === '/' && !pool.isOracleActive) {
			e.preventDefault();
			startAsking();
		}
	}

	async function submitQuery() {
		if (!question.trim()) return;

		queryStatus = 'querying';

		const result = await askOracle(question.trim(), selectedMode);

		if (result.success) {
			queryStatus = 'success';
			response = result.response || 'The pool is silent...';
			setTimeout(() => {
				queryStatus = 'idle';
				question = '';
				pool.isOracleActive = false;
				response = '';
				pool.isStill = false;
			}, 8000);
		} else {
			queryStatus = 'error';
			errorMessage = result.error || 'Failed to query';
			setTimeout(() => {
				queryStatus = 'idle';
				errorMessage = '';
			}, 3000);
		}
	}

	function cancel() {
		pool.isOracleActive = false;
		question = '';
		queryStatus = 'idle';
		response = '';
		pool.isStill = false;
	}

	function selectMode(mode: 'patterns' | 'temporal' | 'relational') {
		selectedMode = mode;
	}

	$effect(() => {
		if (isAsking && inputRef) {
			inputRef.focus();
		}
	});
</script>

<svelte:window onkeydown={handleGlobalKeydown} />

{#if pool.isStill && !isAsking && queryStatus === 'idle'}
	<div
		class="oracle-prompt"
		role="button"
		tabindex="0"
		onclick={startAsking}
		onkeydown={(e) => e.key === 'Enter' && startAsking()}
	>
		<span class="prompt">ask the pool...</span>
		<span class="shortcut">press / or click</span>
	</div>
{/if}

{#if isAsking && queryStatus !== 'success'}
	<div class="oracle-input">
		<input
			type="text"
			bind:this={inputRef}
			bind:value={question}
			placeholder="what patterns do you see?"
			disabled={queryStatus === 'querying'}
			onkeydown={(e) => {
				if (e.key === 'Enter') submitQuery();
				if (e.key === 'Escape') cancel();
			}}
		/>
		<div class="modes">
			<button
				class:active={selectedMode === 'patterns'}
				onclick={() => selectMode('patterns')}
				disabled={queryStatus === 'querying'}
			>
				patterns
			</button>
			<button
				class:active={selectedMode === 'temporal'}
				onclick={() => selectMode('temporal')}
				disabled={queryStatus === 'querying'}
			>
				time
			</button>
			<button
				class:active={selectedMode === 'relational'}
				onclick={() => selectMode('relational')}
				disabled={queryStatus === 'querying'}
			>
				people
			</button>
		</div>
		{#if queryStatus === 'querying'}
			<div class="status querying">consulting the depths...</div>
		{:else if queryStatus === 'error'}
			<div class="status error">{errorMessage}</div>
		{:else}
			<div class="hint">enter to ask / esc to cancel</div>
		{/if}
	</div>
{/if}

{#if queryStatus === 'success'}
	<div class="oracle-response">
		<div class="response-text">{response}</div>
		<button class="close-btn" onclick={cancel}>close</button>
	</div>
{/if}

<style>
	.oracle-prompt {
		position: absolute;
		bottom: 30%;
		left: 50%;
		transform: translateX(-50%);
		cursor: pointer;
		animation: pulse 2s infinite;
	}

	.prompt {
		color: rgba(255, 255, 255, 0.3);
		font-style: italic;
		font-size: 1.2rem;
		font-family: monospace;
		display: block;
	}

	.shortcut {
		display: block;
		margin-top: 0.5rem;
		font-size: 0.7rem;
		color: rgba(255, 255, 255, 0.15);
		font-family: monospace;
	}

	@keyframes pulse {
		0%,
		100% {
			opacity: 0.3;
		}
		50% {
			opacity: 0.6;
		}
	}

	.oracle-input {
		position: absolute;
		bottom: 25%;
		left: 50%;
		transform: translateX(-50%);
		text-align: center;
		z-index: 100;
	}

	input {
		background: rgba(255, 255, 255, 0.1);
		border: 1px solid rgba(255, 255, 255, 0.2);
		padding: 1rem 2rem;
		font-size: 1.2rem;
		color: white;
		width: 400px;
		border-radius: 0.5rem;
		outline: none;
		font-family: monospace;
	}

	input:focus {
		border-color: rgba(255, 255, 255, 0.4);
	}

	input:disabled {
		opacity: 0.5;
	}

	input::placeholder {
		color: rgba(255, 255, 255, 0.3);
	}

	.modes {
		margin-top: 1rem;
		display: flex;
		gap: 0.5rem;
		justify-content: center;
	}

	.modes button {
		background: rgba(255, 255, 255, 0.05);
		border: 1px solid rgba(255, 255, 255, 0.1);
		padding: 0.5rem 1rem;
		color: rgba(255, 255, 255, 0.5);
		border-radius: 0.25rem;
		cursor: pointer;
		font-size: 0.8rem;
		font-family: monospace;
		transition: all 0.2s;
	}

	.modes button:hover:not(:disabled) {
		background: rgba(255, 255, 255, 0.1);
		color: white;
	}

	.modes button.active {
		background: rgba(255, 255, 255, 0.15);
		color: white;
		border-color: rgba(255, 255, 255, 0.3);
	}

	.modes button:disabled {
		opacity: 0.5;
		cursor: not-allowed;
	}

	.hint {
		margin-top: 1rem;
		font-size: 0.75rem;
		color: rgba(255, 255, 255, 0.25);
		font-family: monospace;
	}

	.status {
		margin-top: 1rem;
		font-size: 0.9rem;
		font-family: monospace;
	}

	.status.querying {
		color: rgba(100, 200, 255, 0.7);
		animation: pulse 1s infinite;
	}

	.status.error {
		color: rgba(255, 100, 100, 0.9);
	}

	.oracle-response {
		position: absolute;
		bottom: 15%;
		left: 50%;
		transform: translateX(-50%);
		max-width: 600px;
		text-align: center;
		z-index: 100;
		animation: fadeIn 0.5s ease;
	}

	@keyframes fadeIn {
		from {
			opacity: 0;
			transform: translateX(-50%) translateY(20px);
		}
		to {
			opacity: 1;
			transform: translateX(-50%) translateY(0);
		}
	}

	.response-text {
		background: rgba(10, 22, 40, 0.9);
		border: 1px solid rgba(255, 255, 255, 0.1);
		padding: 2rem;
		border-radius: 0.5rem;
		color: rgba(255, 255, 255, 0.8);
		font-size: 1rem;
		line-height: 1.6;
		font-family: monospace;
	}

	.close-btn {
		margin-top: 1rem;
		background: rgba(255, 255, 255, 0.05);
		border: 1px solid rgba(255, 255, 255, 0.1);
		padding: 0.5rem 1.5rem;
		color: rgba(255, 255, 255, 0.5);
		border-radius: 0.25rem;
		cursor: pointer;
		font-size: 0.8rem;
		font-family: monospace;
	}

	.close-btn:hover {
		background: rgba(255, 255, 255, 0.1);
		color: white;
	}
</style>
