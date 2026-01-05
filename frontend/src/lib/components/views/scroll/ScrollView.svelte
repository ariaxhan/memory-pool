<script lang="ts">
	import { onMount } from 'svelte';
	import { pool } from '$lib/state/pool.svelte';
	import { api } from '$lib/api/client';

	let scrollY = $state(0);
	let containerElement: HTMLDivElement;
	let loading = $state(true);
	let error = $state<string | null>(null);
	let memories = $state<any[]>([]);
	let synthesis = $state<any[]>([]);
	let people = $state<any[]>([]);
	let inputText = $state('');
	let searchActive = $state(false);
	let searchQuery = $state('');

	// Load pool data
	async function loadData() {
		loading = true;
		error = null;
		try {
			const [matterData, synthesisData, peopleData] = await Promise.all([
				api.getMatter(),
				api.getSynthesis(),
				api.getPeopleDetails().catch(() => ({ people: [] }))
			]);
			memories = matterData;
			synthesis = synthesisData;
			people = peopleData.people;
		} catch (e) {
			error = e instanceof Error ? e.message : 'Failed to load pool data';
			console.error('Pool data load error:', e);
		} finally {
			loading = false;
		}
	}

	function handleScroll(e: Event) {
		const target = e.target as HTMLDivElement;
		scrollY = target.scrollTop;
		
		// Update pool depth based on scroll
		if (containerElement) {
			const maxScroll = containerElement.scrollHeight - containerElement.clientHeight;
			pool.depth = scrollY / maxScroll;
		}
	}

	// Calculate current zone based on scroll
	let currentZone = $derived.by(() => {
		const pct = pool.depth;
		if (pct < 0.1) return 'sky';
		if (pct < 0.25) return 'surface';
		if (pct < 0.4) return 'shallow';
		if (pct < 0.6) return 'mid';
		if (pct < 0.85) return 'deep';
		return 'floor';
	});

	// Separate outputs by type
	let medicineOutputs = $derived(synthesis.filter((s: any) => s.type === 'medicine'));
	let fuelOutputs = $derived(synthesis.filter((s: any) => s.type === 'fuel'));
	let materialOutputs = $derived(synthesis.filter((s: any) => s.type === 'material'));
	let toxinOutputs = $derived(synthesis.filter((s: any) => s.type === 'toxin'));

	// Filter memories for display
	let visibleMemories = $derived.by(() => {
		if (searchQuery && memories.length > 0) {
			return memories.filter((m: any) => 
				m.raw.toLowerCase().includes(searchQuery.toLowerCase()) ||
				m.tags.toLowerCase().includes(searchQuery.toLowerCase())
			);
		}
		return memories;
	});

	async function handleFeed() {
		if (!inputText.trim()) return;
		
		try {
			await api.createMatter({
				timestamp_actual: new Date().toISOString().split('T')[0],
				timestamp_confidence: 'exact',
				source_type: 'scroll-feed',
				raw: inputText,
				layers: 'self',
				tags: '',
				toxicity: 2,
				nutrient_density: 3,
				decay_state: 'fresh'
			});
			inputText = '';
			await loadData();
		} catch (e) {
			error = e instanceof Error ? e.message : 'Failed to feed pool';
		}
	}

	function handleKeydown(e: KeyboardEvent) {
		if (e.target instanceof HTMLInputElement || e.target instanceof HTMLTextAreaElement) {
			return;
		}

		if (e.key === '/') {
			e.preventDefault();
			searchActive = true;
		} else if (e.key === 'Escape') {
			searchActive = false;
			searchQuery = '';
			pool.selectedId = null;
		}
	}

	onMount(() => {
		loadData();
		// Start at mid depth
		setTimeout(() => {
			if (containerElement) {
				const maxScroll = containerElement.scrollHeight - containerElement.clientHeight;
				containerElement.scrollTop = maxScroll * 0.4;
			}
		}, 100);
	});
</script>

<svelte:window onkeydown={handleKeydown} />

<div class="scroll-view" bind:this={containerElement} onscroll={handleScroll}>
	{#if loading}
		<div class="loading-overlay">
			<div class="loading-pulse"></div>
			<span>Pool awakening...</span>
		</div>
	{:else if error}
		<div class="error-overlay">
			<p>{error}</p>
			<button onclick={loadData}>Retry</button>
		</div>
	{:else}
		<div class="scroll-content">
			<!-- Sky zone - input area -->
			<section class="zone zone-sky">
				<div class="zone-label">SKY</div>
				<div class="input-zone">
					<div class="input-label">Feed the pool</div>
					<div class="input-wrapper">
						<textarea
							bind:value={inputText}
							placeholder="Type to feed words like rain..."
							rows="3"
							onkeydown={(e) => {
								if (e.key === 'Enter' && !e.shiftKey) {
									e.preventDefault();
									handleFeed();
								}
							}}
						></textarea>
						{#if inputText.trim()}
							<button class="submit-btn" onclick={handleFeed}>Feed</button>
						{/if}
					</div>
				</div>
			</section>

			<!-- Surface zone - lily pads (medicine) -->
			<section class="zone zone-surface">
				<div class="zone-label">SURFACE</div>
				<div class="outputs-layer">
					{#each medicineOutputs as output, i}
						<button
							class="output-item lily-pad"
							class:selected={pool.selectedId === output.id}
							style="left: {15 + (i % 5) * 18}%; top: {20 + Math.floor(i / 5) * 25}%;"
							onclick={() => pool.selectedId = output.id}
						>
							<span class="output-label">{output.label}</span>
							<span class="output-type">medicine</span>
						</button>
					{/each}
				</div>
			</section>

			<!-- Shallow zone - currents (relationships) -->
			<section class="zone zone-shallow">
				<div class="zone-label">SHALLOW</div>
				<div class="currents-layer">
					{#each people.slice(0, 8) as person, i}
						<div
							class="current"
							style="
								left: {10 + (i % 4) * 25}%;
								top: {30 + Math.floor(i / 4) * 40}%;
								animation-delay: {i * 0.5}s;
							"
						>
							<div class="current-flow"></div>
							<span class="current-label">{person.name}</span>
							<span class="current-count">{person.memory_count}</span>
						</div>
					{/each}
				</div>
			</section>

			<!-- Mid zone - main memory particles -->
			<section class="zone zone-mid">
				<div class="zone-label">MID</div>
				
				<!-- Ambient particles -->
				<div class="water-particles">
					{#each Array(30) as _, i}
						<div
							class="water-particle"
							style="
								left: {Math.random() * 100}%;
								top: {Math.random() * 100}%;
								animation-delay: {Math.random() * 8}s;
							"
						></div>
					{/each}
				</div>

				<!-- Fuel algae -->
				{#each fuelOutputs as output, i}
					<button
						class="output-item algae"
						class:selected={pool.selectedId === output.id}
						style="left: {10 + (i % 8) * 12}%; top: {15 + Math.floor(i / 8) * 20}%;"
						onclick={() => pool.selectedId = output.id}
					>
						<span class="algae-glow"></span>
						<span class="output-label">{output.label}</span>
					</button>
				{/each}

				<!-- Toxin ink clouds -->
				{#each toxinOutputs as output, i}
					<div
						class="output-item ink-cloud"
						class:selected={pool.selectedId === output.id}
						style="left: {20 + (i % 4) * 20}%; top: {40 + Math.floor(i / 4) * 20}%;"
					>
						<div class="ink-diffusion"></div>
						<span class="output-label">{output.label}</span>
					</div>
				{/each}

				<!-- Memory particles -->
				{#each visibleMemories as memory, i}
					<button
						class="memory-particle"
						class:selected={pool.selectedId === memory.id}
						class:high-toxicity={memory.toxicity >= 4}
						class:high-nutrient={memory.nutrient_density >= 4}
						style="
							left: {15 + ((i * 17) % 70)}%;
							top: {10 + ((i * 23) % 80)}%;
							--glow-color: {memory.toxicity >= 4 ? 'var(--glow-coral)' : memory.toxicity >= 3 ? 'var(--glow-amber)' : 'var(--glow-cyan)'};
							animation-delay: {(i % 10) * 0.5}s;
						"
						onclick={() => pool.selectedId = memory.id}
						title={memory.raw.slice(0, 100)}
						aria-label="Memory from {memory.timestamp_actual}"
					>
						<span class="particle-core"></span>
						<span class="particle-glow"></span>
					</button>
				{/each}
			</section>

			<!-- Deep zone - clay deposits (material) -->
			<section class="zone zone-deep">
				<div class="zone-label">DEEP</div>
				<div class="outputs-layer">
					{#each materialOutputs as output, i}
						<button
							class="output-item clay"
							class:selected={pool.selectedId === output.id}
							style="left: {5 + (i % 6) * 16}%; top: {60 + Math.floor(i / 6) * 15}%;"
							onclick={() => pool.selectedId = output.id}
						>
							<span class="clay-texture"></span>
							<span class="output-label">{output.label}</span>
						</button>
					{/each}
				</div>
			</section>

			<!-- Floor zone - sediment -->
			<section class="zone zone-floor">
				<div class="zone-label">FLOOR</div>
				<div class="sediment-layer">
					<div class="sediment-text">
						{memories.length} memories rest here
					</div>
				</div>
			</section>
		</div>
	{/if}

	<!-- Fixed UI overlays -->
	<div class="zone-indicator">
		<span class="current-zone">{currentZone}</span>
		<span class="depth-value">{Math.round(pool.depth * 100)}%</span>
	</div>

	<div class="stats-bar">
		<span>{memories.length} memories</span>
		<span>{synthesis.length} outputs</span>
	</div>

	{#if searchActive}
		<div class="search-overlay">
			<input
				type="text"
				bind:value={searchQuery}
				placeholder="Search memories..."
			/>
			<button 
				onclick={() => { searchActive = false; searchQuery = ''; }}
				aria-label="Close search"
			>
				✕
			</button>
		</div>
	{/if}
</div>

<style>
	.scroll-view {
		position: absolute;
		inset: 0;
		overflow-y: auto;
		overflow-x: hidden;
		scroll-behavior: smooth;
	}

	.loading-overlay,
	.error-overlay {
		position: fixed;
		inset: 0;
		display: flex;
		flex-direction: column;
		align-items: center;
		justify-content: center;
		gap: var(--space-4);
		background: var(--void-0);
		z-index: 100;
	}

	.loading-pulse {
		width: 60px;
		height: 60px;
		border-radius: 50%;
		background: var(--glow-cyan);
		opacity: 0.3;
		animation: pulse-glow 2s var(--ease-water) infinite;
	}

	@keyframes pulse-glow {
		0%, 100% { transform: scale(1); opacity: 0.3; }
		50% { transform: scale(1.2); opacity: 0.6; }
	}

	.error-overlay p {
		color: var(--glow-coral);
	}

	.error-overlay button {
		padding: var(--space-2) var(--space-4);
		background: var(--surface-2);
		border: 1px solid var(--border-visible);
		border-radius: var(--radius-md);
		color: var(--text-primary);
		cursor: pointer;
	}

	.scroll-content {
		min-height: 400vh;
	}

	.zone {
		min-height: 100vh;
		position: relative;
		padding: var(--space-8);
	}

	.zone-sky {
		background: linear-gradient(180deg, var(--void-3) 0%, var(--void-1) 100%);
		display: flex;
		align-items: center;
		justify-content: center;
		min-height: 60vh;
	}

	.zone-surface {
		background: linear-gradient(180deg, var(--void-2) 0%, var(--void-1) 100%);
		min-height: 40vh;
	}

	.zone-shallow {
		background: linear-gradient(180deg, var(--void-1) 0%, var(--void-0) 100%);
		min-height: 50vh;
	}

	.zone-mid {
		background: var(--void-0);
		min-height: 150vh;
	}

	.zone-deep {
		background: linear-gradient(180deg, var(--void-0) 0%, #030508 100%);
		min-height: 80vh;
	}

	.zone-floor {
		background: linear-gradient(180deg, #030508 0%, #010203 100%);
		min-height: 60vh;
		display: flex;
		align-items: center;
		justify-content: center;
	}

	.zone-label {
		position: absolute;
		top: var(--space-4);
		left: var(--space-4);
		font-family: var(--font-mono);
		font-size: var(--text-xs);
		text-transform: uppercase;
		letter-spacing: var(--tracking-wide);
		color: var(--text-ghost);
		z-index: 5;
	}

	/* Input zone */
	.input-zone {
		width: 100%;
		max-width: 600px;
		text-align: center;
	}

	.input-label {
		font-size: var(--text-lg);
		color: var(--text-secondary);
		margin-bottom: var(--space-4);
	}

	.input-wrapper {
		position: relative;
	}

	.input-wrapper textarea {
		width: 100%;
		padding: var(--space-4);
		background: var(--surface-1);
		border: 1px solid var(--border-subtle);
		border-radius: var(--radius-lg);
		color: var(--text-primary);
		font-family: var(--font-sans);
		font-size: var(--text-base);
		resize: none;
		transition: all var(--duration-fast) var(--ease-water);
	}

	.input-wrapper textarea:focus {
		outline: none;
		border-color: var(--glow-cyan);
		box-shadow: 0 0 20px rgba(92, 207, 230, 0.1);
	}

	.submit-btn {
		position: absolute;
		bottom: var(--space-2);
		right: var(--space-2);
		padding: var(--space-2) var(--space-4);
		background: var(--glow-cyan);
		border: none;
		border-radius: var(--radius-md);
		color: var(--void-0);
		font-size: var(--text-sm);
		font-weight: 500;
		cursor: pointer;
		transition: all var(--duration-fast) var(--ease-water);
	}

	.submit-btn:hover {
		background: var(--glow-teal);
		transform: translateY(-1px);
	}

	/* Outputs and particles */
	.outputs-layer,
	.currents-layer {
		position: relative;
		width: 100%;
		height: 100%;
	}

	.output-item {
		position: absolute;
		padding: var(--space-2) var(--space-3);
		background: rgba(8, 11, 16, 0.6);
		border: 1px solid var(--border-subtle);
		border-radius: var(--radius-md);
		color: var(--text-secondary);
		font-size: var(--text-sm);
		cursor: pointer;
		transition: all var(--duration-fast) var(--ease-water);
		backdrop-filter: blur(4px);
	}

	.output-item:hover,
	.output-item.selected {
		border-color: var(--glow-cyan);
		color: var(--text-primary);
		transform: scale(1.05);
	}

	.output-label {
		display: block;
		font-weight: 500;
	}

	.output-type {
		display: block;
		font-size: var(--text-xs);
		color: var(--text-ghost);
		margin-top: var(--space-1);
	}

	/* Lily pads */
	.lily-pad {
		background: rgba(65, 181, 160, 0.2);
		border-color: var(--glow-teal);
	}

	/* Algae */
	.algae {
		background: rgba(92, 207, 230, 0.15);
		border-color: var(--glow-cyan);
	}

	.algae-glow {
		display: block;
		width: 8px;
		height: 8px;
		background: var(--glow-cyan);
		border-radius: 50%;
		margin: 0 auto var(--space-1);
		animation: pulse-glow 2s var(--ease-water) infinite;
	}

	/* Ink clouds */
	.ink-cloud {
		background: rgba(232, 90, 90, 0.1);
		border-color: var(--glow-coral);
		pointer-events: none;
	}

	.ink-diffusion {
		position: absolute;
		inset: -20px;
		background: radial-gradient(circle, rgba(232, 90, 90, 0.2) 0%, transparent 70%);
		border-radius: 50%;
		animation: diffuse 4s var(--ease-water) infinite;
	}

	@keyframes diffuse {
		0%, 100% { transform: scale(1); opacity: 0.3; }
		50% { transform: scale(1.5); opacity: 0.1; }
	}

	/* Clay */
	.clay {
		background: rgba(160, 154, 140, 0.2);
		border-color: var(--text-muted);
	}

	/* Currents */
	.current {
		position: absolute;
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: var(--space-1);
	}

	.current-flow {
		width: 60px;
		height: 60px;
		border: 2px solid var(--glow-cyan);
		border-radius: 50%;
		opacity: 0.3;
		animation: current-pulse 3s var(--ease-water) infinite;
	}

	@keyframes current-pulse {
		0%, 100% { transform: scale(1); opacity: 0.3; }
		50% { transform: scale(1.3); opacity: 0.1; }
	}

	.current-label {
		font-size: var(--text-sm);
		color: var(--text-secondary);
	}

	.current-count {
		font-size: var(--text-xs);
		color: var(--text-ghost);
		font-family: var(--font-mono);
	}

	/* Water particles */
	.water-particles {
		position: absolute;
		inset: 0;
		pointer-events: none;
	}

	.water-particle {
		position: absolute;
		width: 2px;
		height: 2px;
		background: rgba(92, 207, 230, 0.4);
		border-radius: 50%;
		animation: drift 8s var(--ease-water) infinite;
	}

	@keyframes drift {
		0%, 100% { transform: translate(0, 0); }
		25% { transform: translate(10px, -10px); }
		50% { transform: translate(-5px, 10px); }
		75% { transform: translate(-10px, -5px); }
	}

	/* Memory particles */
	.memory-particle {
		position: absolute;
		width: 16px;
		height: 16px;
		border: none;
		background: transparent;
		cursor: pointer;
		padding: 0;
		animation: drift 10s var(--ease-water) infinite;
		z-index: 2;
	}

	.particle-core {
		position: absolute;
		inset: 20%;
		background: var(--glow-color);
		border-radius: 50%;
		opacity: 0.8;
		transition: all var(--duration-fast) var(--ease-water);
	}

	.particle-glow {
		position: absolute;
		inset: 0;
		background: radial-gradient(circle, var(--glow-color) 0%, transparent 70%);
		opacity: 0.3;
		border-radius: 50%;
		animation: pulse-glow 3s var(--ease-water) infinite;
	}

	.memory-particle:hover .particle-core,
	.memory-particle.selected .particle-core {
		transform: scale(1.5);
		opacity: 1;
	}

	.memory-particle:hover .particle-glow,
	.memory-particle.selected .particle-glow {
		opacity: 0.6;
		transform: scale(2);
	}

	.memory-particle.high-toxicity .particle-core {
		animation: pulse-danger 2s var(--ease-water) infinite;
	}

	@keyframes pulse-danger {
		0%, 100% { opacity: 0.8; }
		50% { opacity: 1; filter: brightness(1.3); }
	}

	/* Sediment */
	.sediment-layer {
		text-align: center;
	}

	.sediment-text {
		font-size: var(--text-sm);
		color: var(--text-ghost);
		font-family: var(--font-mono);
	}

	/* Fixed UI */
	.zone-indicator {
		position: fixed;
		left: var(--space-4);
		top: 50%;
		transform: translateY(-50%);
		z-index: 50;
		display: flex;
		flex-direction: column;
		gap: var(--space-2);
	}

	.current-zone,
	.depth-value {
		font-family: var(--font-mono);
		font-size: var(--text-sm);
		padding: var(--space-2) var(--space-3);
		background: rgba(8, 11, 16, 0.8);
		border: 1px solid var(--border-subtle);
		border-radius: var(--radius-sm);
		backdrop-filter: blur(8px);
	}

	.current-zone {
		text-transform: uppercase;
		color: var(--glow-cyan);
	}

	.depth-value {
		color: var(--text-secondary);
	}

	.stats-bar {
		position: fixed;
		top: var(--space-4);
		left: var(--space-4);
		display: flex;
		gap: var(--space-3);
		z-index: 50;
	}

	.stats-bar span {
		font-family: var(--font-mono);
		font-size: var(--text-xs);
		padding: var(--space-1) var(--space-2);
		background: rgba(8, 11, 16, 0.6);
		border-radius: var(--radius-sm);
		color: var(--text-ghost);
		backdrop-filter: blur(4px);
	}

	/* Search overlay */
	.search-overlay {
		position: fixed;
		top: var(--space-4);
		right: var(--space-4);
		display: flex;
		gap: var(--space-2);
		z-index: 50;
	}

	.search-overlay input {
		padding: var(--space-2) var(--space-3);
		background: rgba(8, 11, 16, 0.9);
		border: 1px solid var(--glow-cyan);
		border-radius: var(--radius-md);
		color: var(--text-primary);
		font-size: var(--text-sm);
		min-width: 250px;
		backdrop-filter: blur(8px);
	}

	.search-overlay input:focus {
		outline: none;
		box-shadow: 0 0 20px rgba(92, 207, 230, 0.2);
	}

	.search-overlay button {
		padding: var(--space-2) var(--space-3);
		background: rgba(8, 11, 16, 0.9);
		border: 1px solid var(--border-subtle);
		border-radius: var(--radius-md);
		color: var(--text-secondary);
		cursor: pointer;
		backdrop-filter: blur(8px);
	}

	.search-overlay button:hover {
		border-color: var(--glow-coral);
		color: var(--glow-coral);
	}
</style>
