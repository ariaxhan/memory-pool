<script lang="ts">
	import Scene from '$lib/pool/Scene.svelte';
	import { pool } from '$lib/state/pool.svelte';
	import { loadPoolData } from '$lib/api/loader';

	$effect(() => {
		loadPoolData();
	});

	function handleWheel(e: WheelEvent) {
		e.preventDefault();
		pool.viewDepth = Math.max(0, Math.min(1, pool.viewDepth + e.deltaY * 0.001));
	}
</script>

<svelte:window onwheel={handleWheel} />

<div class="pool-container">
	<Scene
		memories={pool.memories}
		outputs={pool.outputs}
		depth={pool.viewDepth}
	/>

	{#if pool.loading}
		<div class="loading">Descending into the pool...</div>
	{/if}

	{#if pool.error}
		<div class="error">{pool.error}</div>
	{/if}

	<div class="depth-indicator">
		{Math.round(pool.viewDepth * 100)}% depth
	</div>

	<div class="stats">
		<span>{pool.memoryCount} memories</span>
		<span>{pool.outputCount} outputs</span>
		<span>{pool.health?.health ?? 'unknown'}</span>
	</div>
</div>

<style>
	.pool-container {
		width: 100vw;
		height: 100vh;
		position: relative;
		background: #0a1628;
	}

	.loading,
	.error {
		position: absolute;
		top: 50%;
		left: 50%;
		transform: translate(-50%, -50%);
		color: rgba(255, 255, 255, 0.5);
		font-family: monospace;
		font-size: 0.875rem;
		pointer-events: none;
	}

	.error {
		color: #f87171;
		max-width: 400px;
		text-align: center;
		padding: 1rem;
		background: rgba(0, 0, 0, 0.5);
		border-radius: 8px;
	}

	.depth-indicator {
		position: absolute;
		bottom: 1rem;
		right: 1rem;
		color: rgba(255, 255, 255, 0.3);
		font-size: 0.8rem;
		font-family: monospace;
	}

	.stats {
		position: absolute;
		top: 1rem;
		left: 1rem;
		display: flex;
		gap: 1rem;
		color: rgba(255, 255, 255, 0.4);
		font-size: 0.75rem;
		font-family: monospace;
	}

	.stats span {
		padding: 0.25rem 0.5rem;
		background: rgba(0, 0, 0, 0.3);
		border-radius: 4px;
	}
</style>
