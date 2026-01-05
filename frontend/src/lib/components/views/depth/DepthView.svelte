<script lang="ts">
	import { onMount } from 'svelte';
	import { views } from '$lib/state/views.svelte';
	import Fragment from './Fragment.svelte';
	import NoiseField from './NoiseField.svelte';
	import DepthInput from './DepthInput.svelte';
	import DepthOracle from './DepthOracle.svelte';
	import { fetchMatter, matter } from '$lib/stores/matter';
	import { fetchSynthesis, synthesis } from '$lib/stores/synthesis';

	let viewportWidth = $state(0);
	let viewportHeight = $state(0);
	let scrollX = $state(0);
	let scrollY = $state(0);
	let mouseX = $state(0);
	let mouseY = $state(0);
	let isOracleMode = $state(false);
	let selectedFragmentId = $state<string | null>(null);
	let searchQuery = $state('');
	let poolElement: HTMLDivElement;

	// Pool dimensions (larger than viewport for exploration)
	const POOL_WIDTH = 3000;
	const POOL_HEIGHT = 2000;

	// Generate fragment positions based on memory data
	let fragmentPositions = $derived.by(() => {
		const positions: Map<string, { x: number; y: number; z: number }> = new Map();
		const memories = $matter || [];

		memories.forEach((m, i) => {
			// Use hash of id for deterministic positioning
			const hash = hashCode(m.id);
			const x = (hash % POOL_WIDTH);
			const y = ((hash * 7) % POOL_HEIGHT);
			// z affects glow intensity/size
			const z = (m.nutrient_density - m.toxicity) / 10 + 0.5;
			positions.set(m.id, { x, y, z });
		});

		return positions;
	});

	// Visible fragments (in viewport + margin)
	let visibleFragments = $derived.by(() => {
		const memories = $matter || [];
		const margin = 200;

		return memories.filter(m => {
			const pos = fragmentPositions.get(m.id);
			if (!pos) return false;

			const inViewX = pos.x >= scrollX - margin && pos.x <= scrollX + viewportWidth + margin;
			const inViewY = pos.y >= scrollY - margin && pos.y <= scrollY + viewportHeight + margin;

			return inViewX && inViewY;
		});
	});

	// Search results
	let searchResults = $derived.by(() => {
		if (!searchQuery.trim()) return new Set<string>();
		const query = searchQuery.toLowerCase();
		const memories = $matter || [];

		return new Set(
			memories
				.filter(m => m.raw.toLowerCase().includes(query))
				.map(m => m.id)
		);
	});

	function hashCode(str: string): number {
		let hash = 0;
		for (let i = 0; i < str.length; i++) {
			const char = str.charCodeAt(i);
			hash = ((hash << 5) - hash) + char;
			hash = hash & hash;
		}
		return Math.abs(hash);
	}

	function handleScroll(e: WheelEvent) {
		e.preventDefault();
		const speed = 1.5;
		scrollX = Math.max(0, Math.min(POOL_WIDTH - viewportWidth, scrollX + e.deltaX * speed));
		scrollY = Math.max(0, Math.min(POOL_HEIGHT - viewportHeight, scrollY + e.deltaY * speed));
	}

	function handleMouseMove(e: MouseEvent) {
		mouseX = e.clientX;
		mouseY = e.clientY;
	}

	function handleKeydown(e: KeyboardEvent) {
		// Let view switcher handle WASD
		if (['w', 'a', 's', 'd'].includes(e.key.toLowerCase()) && !isOracleMode) {
			return;
		}

		if (e.key === '/' && !isOracleMode) {
			e.preventDefault();
			isOracleMode = true;
			return;
		}

		if (e.key === 'Escape') {
			if (isOracleMode) {
				isOracleMode = false;
				searchQuery = '';
			} else if (selectedFragmentId) {
				selectedFragmentId = null;
			}
			return;
		}

		// Arrow keys for navigation
		const step = e.shiftKey ? 200 : 50;
		if (e.key === 'ArrowUp') {
			e.preventDefault();
			scrollY = Math.max(0, scrollY - step);
		} else if (e.key === 'ArrowDown') {
			e.preventDefault();
			scrollY = Math.min(POOL_HEIGHT - viewportHeight, scrollY + step);
		} else if (e.key === 'ArrowLeft') {
			e.preventDefault();
			scrollX = Math.max(0, scrollX - step);
		} else if (e.key === 'ArrowRight') {
			e.preventDefault();
			scrollX = Math.min(POOL_WIDTH - viewportWidth, scrollX + step);
		}
	}

	function selectFragment(id: string) {
		selectedFragmentId = selectedFragmentId === id ? null : id;
	}

	onMount(() => {
		fetchMatter({});
		fetchSynthesis();

		// Easter egg: log on enter
		if (views.secretsUnlocked.includes('pool-whisper')) {
			console.log('%c[DEPTH] The fragments whisper back...', 'color: #41b5a0; font-style: italic;');
		}

		// Start at center
		scrollX = (POOL_WIDTH - viewportWidth) / 2;
		scrollY = (POOL_HEIGHT - viewportHeight) / 2;
	});
</script>

<svelte:window
	onkeydown={handleKeydown}
	onmousemove={handleMouseMove}
/>

<div
	class="depth-view"
	bind:this={poolElement}
	bind:clientWidth={viewportWidth}
	bind:clientHeight={viewportHeight}
	onwheel={handleScroll}
	role="application"
	aria-label="Text pool visualization"
>
	<!-- Noise field (bacteria) -->
	<NoiseField
		width={POOL_WIDTH}
		height={POOL_HEIGHT}
		{scrollX}
		{scrollY}
		{mouseX}
		{mouseY}
		intensity={($matter || []).length / 100}
	/>

	<!-- Fragments layer -->
	<div
		class="fragments-layer"
		style:transform="translate({-scrollX}px, {-scrollY}px)"
	>
		{#each visibleFragments as memory (memory.id)}
			{@const pos = fragmentPositions.get(memory.id)}
			{#if pos}
				<Fragment
					{memory}
					x={pos.x}
					y={pos.y}
					z={pos.z}
					mouseX={mouseX + scrollX}
					mouseY={mouseY + scrollY}
					selected={selectedFragmentId === memory.id}
					highlighted={searchResults.has(memory.id)}
					dimmed={searchQuery.length > 0 && !searchResults.has(memory.id)}
					onclick={() => selectFragment(memory.id)}
				/>
			{/if}
		{/each}
	</div>

	<!-- Synthesis outputs as glowing text -->
	<div class="outputs-layer" style:transform="translate({-scrollX}px, {-scrollY}px)">
		{#each $synthesis || [] as output, i}
			{@const x = 100 + (hashCode(output.id) % (POOL_WIDTH - 200))}
			{@const y = 100 + ((hashCode(output.id) * 13) % (POOL_HEIGHT - 200))}
			<div
				class="output-text"
				class:medicine={output.type === 'medicine'}
				class:material={output.type === 'material'}
				class:fuel={output.type === 'fuel'}
				class:toxin={output.type === 'toxin'}
				style:left="{x}px"
				style:top="{y}px"
			>
				{output.label}
			</div>
		{/each}
	</div>

	<!-- Selected fragment detail -->
	{#if selectedFragmentId}
		{@const selectedMemory = ($matter || []).find(m => m.id === selectedFragmentId)}
		{#if selectedMemory}
			<div class="fragment-detail">
				<div class="detail-header">
					<span class="detail-date">{selectedMemory.timestamp_actual}</span>
					<button class="close-btn" onclick={() => selectedFragmentId = null}>x</button>
				</div>
				<div class="detail-content">{selectedMemory.raw}</div>
				<div class="detail-meta">
					<span class="meta-tag">{selectedMemory.layers}</span>
					{#if selectedMemory.tags}
						<span class="meta-tags">{selectedMemory.tags}</span>
					{/if}
				</div>
			</div>
		{/if}
	{/if}

	<!-- Input zone -->
	<DepthInput onfeed={(text) => console.log('Feed:', text)} />

	<!-- Oracle mode -->
	{#if isOracleMode}
		<DepthOracle
			bind:query={searchQuery}
			onclose={() => { isOracleMode = false; searchQuery = ''; }}
		/>
	{/if}

	<!-- Position indicator -->
	<div class="position-indicator">
		<div class="minimap">
			<div
				class="viewport-indicator"
				style:left="{(scrollX / POOL_WIDTH) * 100}%"
				style:top="{(scrollY / POOL_HEIGHT) * 100}%"
				style:width="{(viewportWidth / POOL_WIDTH) * 100}%"
				style:height="{(viewportHeight / POOL_HEIGHT) * 100}%"
			></div>
		</div>
		<span class="fragment-count">{($matter || []).length} fragments</span>
	</div>
</div>

<style>
	.depth-view {
		position: absolute;
		inset: 0;
		background: #0a0a0a;
		overflow: hidden;
		cursor: crosshair;
	}

	.fragments-layer,
	.outputs-layer {
		position: absolute;
		top: 0;
		left: 0;
		pointer-events: none;
	}

	.fragments-layer {
		pointer-events: auto;
	}

	.output-text {
		position: absolute;
		font-family: var(--font-mono);
		font-size: var(--text-sm);
		padding: var(--space-2) var(--space-3);
		border-radius: var(--radius-sm);
		white-space: nowrap;
		pointer-events: none;
		animation: output-pulse 4s var(--ease-water) infinite;
	}

	.output-text.medicine {
		color: var(--glow-teal);
		text-shadow: 0 0 20px var(--glow-teal);
	}

	.output-text.material {
		color: var(--glow-amber);
		text-shadow: 0 0 20px var(--glow-amber);
	}

	.output-text.fuel {
		color: #ff8844;
		text-shadow: 0 0 20px #ff8844;
	}

	.output-text.toxin {
		color: var(--glow-violet);
		text-shadow: 0 0 20px var(--glow-violet);
		animation: toxin-glitch 3s steps(1) infinite;
	}

	@keyframes output-pulse {
		0%, 100% { opacity: 0.6; }
		50% { opacity: 1; }
	}

	@keyframes toxin-glitch {
		0%, 95%, 100% { transform: none; }
		96% { transform: translateX(-2px); }
		97% { transform: translateX(2px) skewX(-5deg); }
		98% { transform: translateX(-1px); }
	}

	.fragment-detail {
		position: fixed;
		right: var(--space-6);
		top: 50%;
		transform: translateY(-50%);
		width: 320px;
		background: rgba(10, 10, 10, 0.95);
		border: 1px solid var(--border-visible);
		border-radius: var(--radius-md);
		padding: var(--space-4);
		z-index: 50;
		animation: slide-in-right var(--duration-normal) var(--ease-out);
	}

	@keyframes slide-in-right {
		from {
			opacity: 0;
			transform: translateY(-50%) translateX(20px);
		}
		to {
			opacity: 1;
			transform: translateY(-50%) translateX(0);
		}
	}

	.detail-header {
		display: flex;
		justify-content: space-between;
		align-items: center;
		margin-bottom: var(--space-3);
	}

	.detail-date {
		font-family: var(--font-mono);
		font-size: var(--text-sm);
		color: var(--text-muted);
	}

	.close-btn {
		background: none;
		border: none;
		color: var(--text-secondary);
		cursor: pointer;
		font-size: var(--text-lg);
		padding: var(--space-1);
	}

	.close-btn:hover {
		color: var(--text-primary);
	}

	.detail-content {
		color: var(--text-primary);
		line-height: var(--leading-relaxed);
		margin-bottom: var(--space-3);
	}

	.detail-meta {
		display: flex;
		gap: var(--space-2);
		flex-wrap: wrap;
	}

	.meta-tag, .meta-tags {
		font-size: var(--text-xs);
		padding: var(--space-1) var(--space-2);
		background: var(--surface-1);
		border-radius: var(--radius-sm);
		color: var(--text-secondary);
	}

	.position-indicator {
		position: fixed;
		bottom: var(--space-20, 5rem);
		right: var(--space-4);
		display: flex;
		flex-direction: column;
		align-items: flex-end;
		gap: var(--space-2);
		z-index: 40;
	}

	.minimap {
		width: 80px;
		height: 50px;
		background: rgba(255, 255, 255, 0.05);
		border: 1px solid var(--border-subtle);
		border-radius: var(--radius-sm);
		position: relative;
		overflow: hidden;
	}

	.viewport-indicator {
		position: absolute;
		background: rgba(92, 207, 230, 0.3);
		border: 1px solid var(--glow-cyan);
	}

	.fragment-count {
		font-family: var(--font-mono);
		font-size: var(--text-xs);
		color: var(--text-muted);
	}
</style>
