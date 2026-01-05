<script lang="ts">
	import Scene from '$lib/pool/Scene.svelte';
	import MemoryDetail from '$lib/ui/MemoryDetail.svelte';
	import FeedInput from '$lib/ui/FeedInput.svelte';
	import StillDetector from '$lib/ui/StillDetector.svelte';
	import OraclePrompt from '$lib/ui/OraclePrompt.svelte';
	import KeyboardShortcuts from '$lib/ui/KeyboardShortcuts.svelte';
	import PoolOverlay from '$lib/ui/PoolOverlay.svelte';
	import { pool } from '$lib/state/pool.svelte';
	import { loadPoolData } from '$lib/api/loader';

	let cursorPosition = $state({ x: 0, z: 0 });
	let showCurrents = $state(false);

	$effect(() => {
		loadPoolData();
	});

	function handleWheel(e: WheelEvent) {
		e.preventDefault();
		pool.viewDepth = Math.max(0, Math.min(1, pool.viewDepth + e.deltaY * 0.001));
	}

	function handleMouseMove(e: MouseEvent) {
		cursorPosition.x = (e.clientX / window.innerWidth) * 2 - 1;
		cursorPosition.z = (e.clientY / window.innerHeight) * 2 - 1;
	}

	function toggleCurrents() {
		showCurrents = !showCurrents;
	}

	function refresh() {
		loadPoolData();
	}
</script>

<svelte:window onwheel={handleWheel} onmousemove={handleMouseMove} />

<StillDetector />
<KeyboardShortcuts onToggleCurrents={toggleCurrents} onRefresh={refresh} />

<div class="pool-container">
	<Scene
		memories={pool.memories}
		outputs={pool.outputs}
		depth={pool.viewDepth}
		{cursorPosition}
		{showCurrents}
		people={pool.people}
	/>

	<FeedInput />
	<OraclePrompt />
	<MemoryDetail />
	<PoolOverlay depth={pool.viewDepth} />

	<div class="controls">
		<button
			class="control-btn"
			class:active={showCurrents}
			onclick={toggleCurrents}
			title="Toggle relationship currents (c)"
		>
			currents
		</button>
		<button class="control-btn" onclick={refresh} title="Refresh pool data (r)">refresh</button>
	</div>

	{#if pool.error && !pool.loading}
		<div class="status error">{pool.error}</div>
	{/if}

	<div class="depth-indicator">
		<span class="depth-value">{Math.round(pool.viewDepth * 100)}%</span>
		{#if pool.isStill}
			<span class="still-badge">listening</span>
		{/if}
	</div>

	<div class="stats">
		<span>{pool.memories.length} memories</span>
		<span>{pool.outputs.length} outputs</span>
		{#if pool.health}
			<span class="health" class:thriving={pool.health.health === 'thriving'}
				>{pool.health.health}</span
			>
		{/if}
	</div>
</div>

<style>
	.pool-container {
		width: 100vw;
		height: 100vh;
		position: relative;
		background: #0a1628;
		overflow: hidden;
	}

	.controls {
		position: absolute;
		bottom: 1rem;
		left: 1rem;
		display: flex;
		gap: 0.5rem;
	}

	.control-btn {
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

	.control-btn:hover {
		background: rgba(255, 255, 255, 0.1);
		color: rgba(255, 255, 255, 0.8);
	}

	.control-btn.active {
		background: rgba(255, 255, 255, 0.15);
		color: white;
		border-color: rgba(255, 255, 255, 0.3);
	}

	.status {
		position: absolute;
		top: 50%;
		left: 50%;
		transform: translate(-50%, -50%);
		color: rgba(255, 255, 255, 0.5);
		font-family: monospace;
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
		display: flex;
		align-items: center;
		gap: 0.5rem;
	}

	.depth-value {
		font-size: 1.2rem;
		color: rgba(255, 255, 255, 0.5);
	}

	.still-badge {
		background: rgba(100, 200, 255, 0.2);
		padding: 0.2rem 0.5rem;
		border-radius: 0.25rem;
		font-size: 0.7rem;
		color: rgba(100, 200, 255, 0.8);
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

	.stats .health {
		text-transform: capitalize;
	}

	.stats .health.thriving {
		color: rgba(100, 255, 150, 0.8);
	}
</style>

