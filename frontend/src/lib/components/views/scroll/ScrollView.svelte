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
	let selectedItem = $state<any | null>(null);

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

	function selectMemory(memory: any) {
		selectedItem = { ...memory, type: 'memory' };
		pool.selectedId = memory.id;
	}

	function selectOutput(output: any) {
		selectedItem = { ...output, type: 'output' };
		pool.selectedId = output.id;
	}

	function closeDetail() {
		selectedItem = null;
		pool.selectedId = null;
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
			closeDetail();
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
	<!-- Nebula background -->
	<div class="nebula-bg"></div>
	<div class="stars"></div>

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
				<div class="zone-header">
					<div class="zone-label">SKY</div>
					<div class="zone-desc">Feed the pool</div>
				</div>
				<div class="input-zone">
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
			</section>

			<!-- Surface zone - medicine outputs -->
			<section class="zone zone-surface">
				<div class="zone-header">
					<div class="zone-label">SURFACE</div>
					<div class="zone-desc">{medicineOutputs.length} medicine outputs</div>
				</div>
				<div class="items-grid">
					{#each medicineOutputs as output}
						<button
							class="item-card medicine"
							class:selected={pool.selectedId === output.id}
							onclick={() => selectOutput(output)}
						>
							<div class="item-glow"></div>
							<div class="item-label">{output.label}</div>
							<div class="item-meta">medicine • {output.concentration}/5</div>
						</button>
					{/each}
				</div>
			</section>

			<!-- Shallow zone - relationships -->
			<section class="zone zone-shallow">
				<div class="zone-header">
					<div class="zone-label">SHALLOW</div>
					<div class="zone-desc">{people.length} relationship currents</div>
				</div>
				<div class="items-grid">
					{#each people.slice(0, 12) as person}
						<div class="item-card current">
							<div class="current-ring"></div>
							<div class="item-label">{person.name}</div>
							<div class="item-meta">{person.memory_count} memories</div>
						</div>
					{/each}
				</div>
			</section>

			<!-- Mid zone - memories and fuel -->
			<section class="zone zone-mid">
				<div class="zone-header">
					<div class="zone-label">MID</div>
					<div class="zone-desc">{visibleMemories.length} memories • {fuelOutputs.length} fuel</div>
				</div>
				
				<!-- Fuel outputs -->
				{#if fuelOutputs.length > 0}
					<div class="subsection">
						<div class="subsection-label">Fuel Outputs</div>
						<div class="items-grid">
							{#each fuelOutputs as output}
								<button
									class="item-card fuel"
									class:selected={pool.selectedId === output.id}
									onclick={() => selectOutput(output)}
								>
									<div class="item-glow"></div>
									<div class="item-label">{output.label}</div>
									<div class="item-meta">fuel • {output.concentration}/5</div>
								</button>
							{/each}
						</div>
					</div>
				{/if}

				<!-- Memories -->
				<div class="subsection">
					<div class="subsection-label">Memory Particles</div>
					<div class="items-grid memories">
						{#each visibleMemories.slice(0, 50) as memory}
							<button
								class="item-card memory"
								class:selected={pool.selectedId === memory.id}
								class:high-toxicity={memory.toxicity >= 4}
								onclick={() => selectMemory(memory)}
								title={memory.raw.slice(0, 100)}
							>
								<div class="memory-particle-glow"></div>
								<div class="item-label">{new Date(memory.timestamp_actual).toLocaleDateString()}</div>
								<div class="item-meta">
									T:{memory.toxicity} N:{memory.nutrient_density}
								</div>
							</button>
						{/each}
					</div>
				</div>
			</section>

			<!-- Deep zone - material and toxins -->
			<section class="zone zone-deep">
				<div class="zone-header">
					<div class="zone-label">DEEP</div>
					<div class="zone-desc">{materialOutputs.length} material • {toxinOutputs.length} toxins</div>
				</div>
				
				{#if materialOutputs.length > 0}
					<div class="subsection">
						<div class="subsection-label">Material Deposits</div>
						<div class="items-grid">
							{#each materialOutputs as output}
								<button
									class="item-card material"
									class:selected={pool.selectedId === output.id}
									onclick={() => selectOutput(output)}
								>
									<div class="item-glow"></div>
									<div class="item-label">{output.label}</div>
									<div class="item-meta">material • {output.concentration}/5</div>
								</button>
							{/each}
						</div>
					</div>
				{/if}

				{#if toxinOutputs.length > 0}
					<div class="subsection">
						<div class="subsection-label">Toxin Clouds</div>
						<div class="items-grid">
							{#each toxinOutputs as output}
								<button
									class="item-card toxin"
									class:selected={pool.selectedId === output.id}
									onclick={() => selectOutput(output)}
								>
									<div class="item-glow"></div>
									<div class="item-label">{output.label}</div>
									<div class="item-meta">toxin • {output.concentration}/5</div>
								</button>
							{/each}
						</div>
					</div>
				{/if}
			</section>

			<!-- Floor zone -->
			<section class="zone zone-floor">
				<div class="zone-header">
					<div class="zone-label">FLOOR</div>
					<div class="zone-desc">Sediment of history</div>
				</div>
				<div class="floor-stats">
					<div>{memories.length} total memories</div>
					<div>{synthesis.length} total outputs</div>
				</div>
			</section>
		</div>
	{/if}

	<!-- Fixed UI -->
	<div class="hud">
		<div class="hud-left">
			<div class="zone-indicator">
				<span class="zone-name">{currentZone}</span>
				<span class="depth-pct">{Math.round(pool.depth * 100)}%</span>
			</div>
		</div>
		<div class="hud-right">
			<button class="hud-btn" onclick={() => searchActive = !searchActive}>
				{searchActive ? '✕' : '🔍'}
			</button>
		</div>
	</div>

	<!-- Search overlay -->
	{#if searchActive}
		<div class="search-panel">
			<input
				type="text"
				bind:value={searchQuery}
				placeholder="Search memories..."
				class="search-input"
			/>
		</div>
	{/if}

	<!-- Detail panel -->
	{#if selectedItem}
		<div class="detail-panel">
			<button class="detail-close" onclick={closeDetail} aria-label="Close">✕</button>
			<div class="detail-content">
				{#if selectedItem.type === 'memory'}
					<div class="detail-header">
						<h3>Memory</h3>
						<div class="detail-date">{new Date(selectedItem.timestamp_actual).toLocaleDateString()}</div>
					</div>
					<div class="detail-body">
						<p>{selectedItem.raw}</p>
					</div>
					<div class="detail-meta">
						<span>Toxicity: {selectedItem.toxicity}/5</span>
						<span>Nutrient: {selectedItem.nutrient_density}/5</span>
						<span>Layers: {selectedItem.layers}</span>
					</div>
				{:else}
					<div class="detail-header">
						<h3>{selectedItem.label}</h3>
						<div class="detail-type">{selectedItem.type}</div>
					</div>
					<div class="detail-body">
						<p>{selectedItem.description}</p>
					</div>
					<div class="detail-meta">
						<span>Concentration: {selectedItem.concentration}/5</span>
						{#if selectedItem.application}
							<span>Application: {selectedItem.application}</span>
						{/if}
					</div>
				{/if}
			</div>
		</div>
	{/if}
</div>

<style>
	/* Galaxy/Nebula Theme - Cold, Icy, Cosmic */
	.scroll-view {
		position: absolute;
		inset: 0;
		overflow-y: auto;
		overflow-x: hidden;
		scroll-behavior: smooth;
		background: #000308;
	}

	/* Nebula background */
	.nebula-bg {
		position: fixed;
		inset: 0;
		background: radial-gradient(ellipse at 20% 30%, rgba(80, 120, 200, 0.15) 0%, transparent 50%),
		            radial-gradient(ellipse at 80% 70%, rgba(120, 80, 200, 0.12) 0%, transparent 50%),
		            radial-gradient(ellipse at 50% 50%, rgba(60, 100, 180, 0.08) 0%, transparent 60%);
		pointer-events: none;
		z-index: 0;
	}

	/* Stars */
	.stars {
		position: fixed;
		inset: 0;
		background-image: 
			radial-gradient(1px 1px at 20% 30%, rgba(180, 200, 255, 0.4), transparent),
			radial-gradient(1px 1px at 60% 70%, rgba(200, 180, 255, 0.3), transparent),
			radial-gradient(1px 1px at 50% 50%, rgba(180, 220, 255, 0.5), transparent),
			radial-gradient(1px 1px at 80% 10%, rgba(200, 200, 255, 0.4), transparent),
			radial-gradient(1px 1px at 90% 60%, rgba(180, 200, 255, 0.3), transparent),
			radial-gradient(1px 1px at 33% 50%, rgba(200, 180, 255, 0.4), transparent),
			radial-gradient(1px 1px at 75% 25%, rgba(180, 220, 255, 0.3), transparent);
		background-size: 200% 200%, 180% 180%, 220% 220%, 190% 190%, 210% 210%, 195% 195%, 205% 205%;
		background-position: 50% 50%;
		animation: twinkle 120s ease-in-out infinite;
		pointer-events: none;
		z-index: 0;
	}

	@keyframes twinkle {
		0%, 100% { opacity: 0.6; }
		50% { opacity: 1; }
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
		background: #000308;
		z-index: 100;
		color: rgba(180, 200, 255, 0.8);
	}

	.loading-pulse {
		width: 60px;
		height: 60px;
		border-radius: 50%;
		background: radial-gradient(circle, rgba(120, 160, 255, 0.6), rgba(80, 120, 200, 0.2));
		animation: cosmic-pulse 2s ease-in-out infinite;
	}

	@keyframes cosmic-pulse {
		0%, 100% { transform: scale(1); opacity: 0.6; }
		50% { transform: scale(1.3); opacity: 1; }
	}

	.error-overlay button {
		padding: var(--space-2) var(--space-4);
		background: rgba(20, 30, 50, 0.8);
		border: 1px solid rgba(120, 160, 255, 0.3);
		border-radius: var(--radius-md);
		color: rgba(180, 200, 255, 0.9);
		cursor: pointer;
		transition: all 0.3s ease;
	}

	.error-overlay button:hover {
		background: rgba(30, 45, 70, 0.9);
		border-color: rgba(120, 160, 255, 0.6);
	}

	.scroll-content {
		position: relative;
		z-index: 1;
		min-height: 400vh;
	}

	/* Zones */
	.zone {
		min-height: 100vh;
		padding: var(--space-12) var(--space-8);
		position: relative;
	}

	.zone-header {
		max-width: 1200px;
		margin: 0 auto var(--space-8);
		text-align: center;
	}

	.zone-label {
		font-family: var(--font-mono);
		font-size: var(--text-xs);
		text-transform: uppercase;
		letter-spacing: 0.3em;
		color: rgba(120, 160, 255, 0.5);
		margin-bottom: var(--space-2);
	}

	.zone-desc {
		font-size: var(--text-sm);
		color: rgba(180, 200, 255, 0.4);
	}

	/* Input zone */
	.input-zone {
		max-width: 600px;
		margin: 0 auto;
		position: relative;
	}

	.input-zone textarea {
		width: 100%;
		padding: var(--space-4);
		background: rgba(10, 15, 30, 0.6);
		border: 1px solid rgba(120, 160, 255, 0.2);
		border-radius: var(--radius-lg);
		color: rgba(200, 220, 255, 0.9);
		font-family: var(--font-sans);
		font-size: var(--text-base);
		resize: none;
		transition: all 0.3s ease;
		backdrop-filter: blur(10px);
	}

	.input-zone textarea:focus {
		outline: none;
		border-color: rgba(120, 160, 255, 0.5);
		box-shadow: 0 0 30px rgba(120, 160, 255, 0.15);
	}

	.input-zone textarea::placeholder {
		color: rgba(120, 160, 255, 0.3);
	}

	.submit-btn {
		position: absolute;
		bottom: var(--space-2);
		right: var(--space-2);
		padding: var(--space-2) var(--space-4);
		background: rgba(80, 120, 200, 0.4);
		border: 1px solid rgba(120, 160, 255, 0.4);
		border-radius: var(--radius-md);
		color: rgba(220, 230, 255, 0.9);
		font-size: var(--text-sm);
		font-weight: 500;
		cursor: pointer;
		transition: all 0.3s ease;
		backdrop-filter: blur(10px);
	}

	.submit-btn:hover {
		background: rgba(100, 140, 220, 0.5);
		border-color: rgba(140, 180, 255, 0.6);
		transform: translateY(-1px);
	}

	/* Items grid */
	.items-grid {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
		gap: var(--space-4);
		max-width: 1200px;
		margin: 0 auto;
	}

	.items-grid.memories {
		grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
		gap: var(--space-3);
	}

	.subsection {
		margin-bottom: var(--space-8);
	}

	.subsection-label {
		font-size: var(--text-xs);
		text-transform: uppercase;
		letter-spacing: 0.2em;
		color: rgba(120, 160, 255, 0.4);
		margin-bottom: var(--space-4);
		text-align: center;
	}

	/* Item cards */
	.item-card {
		position: relative;
		padding: var(--space-4);
		background: rgba(10, 15, 30, 0.4);
		border: 1px solid rgba(120, 160, 255, 0.15);
		border-radius: var(--radius-lg);
		cursor: pointer;
		transition: all 0.3s ease;
		backdrop-filter: blur(8px);
		text-align: center;
	}

	.item-card:hover {
		background: rgba(15, 25, 45, 0.6);
		border-color: rgba(120, 160, 255, 0.4);
		transform: translateY(-2px);
	}

	.item-card.selected {
		background: rgba(20, 35, 60, 0.7);
		border-color: rgba(140, 180, 255, 0.6);
		box-shadow: 0 0 20px rgba(120, 160, 255, 0.2);
	}

	.item-glow {
		position: absolute;
		inset: -10px;
		background: radial-gradient(circle, rgba(120, 160, 255, 0.1), transparent 70%);
		opacity: 0;
		transition: opacity 0.3s ease;
		pointer-events: none;
	}

	.item-card:hover .item-glow {
		opacity: 1;
	}

	.item-label {
		font-size: var(--text-sm);
		font-weight: 500;
		color: rgba(200, 220, 255, 0.9);
		margin-bottom: var(--space-2);
	}

	.item-meta {
		font-size: var(--text-xs);
		color: rgba(120, 160, 255, 0.5);
		font-family: var(--font-mono);
	}

	/* Type-specific styling */
	.item-card.medicine {
		border-color: rgba(100, 200, 180, 0.2);
	}

	.item-card.medicine:hover {
		border-color: rgba(100, 200, 180, 0.4);
	}

	.item-card.fuel {
		border-color: rgba(120, 180, 255, 0.2);
	}

	.item-card.fuel:hover {
		border-color: rgba(120, 180, 255, 0.4);
	}

	.item-card.material {
		border-color: rgba(160, 140, 200, 0.2);
	}

	.item-card.material:hover {
		border-color: rgba(160, 140, 200, 0.4);
	}

	.item-card.toxin {
		border-color: rgba(200, 100, 120, 0.2);
	}

	.item-card.toxin:hover {
		border-color: rgba(200, 100, 120, 0.4);
	}

	.item-card.memory.high-toxicity {
		border-color: rgba(200, 100, 120, 0.3);
	}

	.memory-particle-glow {
		width: 6px;
		height: 6px;
		background: rgba(120, 180, 255, 0.6);
		border-radius: 50%;
		margin: 0 auto var(--space-2);
		animation: cosmic-pulse 2s ease-in-out infinite;
	}

	/* Current rings */
	.current-ring {
		width: 40px;
		height: 40px;
		border: 2px solid rgba(120, 160, 255, 0.3);
		border-radius: 50%;
		margin: 0 auto var(--space-2);
		animation: ring-pulse 3s ease-in-out infinite;
	}

	@keyframes ring-pulse {
		0%, 100% { transform: scale(1); opacity: 0.3; }
		50% { transform: scale(1.2); opacity: 0.6; }
	}

	/* Floor stats */
	.floor-stats {
		text-align: center;
		font-family: var(--font-mono);
		font-size: var(--text-sm);
		color: rgba(120, 160, 255, 0.4);
	}

	.floor-stats div {
		margin-bottom: var(--space-2);
	}

	/* HUD */
	.hud {
		position: fixed;
		inset: var(--space-4);
		display: flex;
		justify-content: space-between;
		align-items: flex-start;
		pointer-events: none;
		z-index: 50;
	}

	.hud-left,
	.hud-right {
		pointer-events: auto;
	}

	.zone-indicator {
		padding: var(--space-3);
		background: rgba(10, 15, 30, 0.8);
		border: 1px solid rgba(120, 160, 255, 0.2);
		border-radius: var(--radius-md);
		backdrop-filter: blur(10px);
	}

	.zone-name {
		display: block;
		font-family: var(--font-mono);
		font-size: var(--text-xs);
		text-transform: uppercase;
		letter-spacing: 0.2em;
		color: rgba(140, 180, 255, 0.8);
		margin-bottom: var(--space-1);
	}

	.depth-pct {
		display: block;
		font-family: var(--font-mono);
		font-size: var(--text-lg);
		color: rgba(180, 200, 255, 0.6);
	}

	.hud-btn {
		padding: var(--space-2) var(--space-3);
		background: rgba(10, 15, 30, 0.8);
		border: 1px solid rgba(120, 160, 255, 0.2);
		border-radius: var(--radius-md);
		color: rgba(180, 200, 255, 0.7);
		cursor: pointer;
		transition: all 0.3s ease;
		backdrop-filter: blur(10px);
	}

	.hud-btn:hover {
		background: rgba(15, 25, 45, 0.9);
		border-color: rgba(120, 160, 255, 0.4);
	}

	/* Search panel */
	.search-panel {
		position: fixed;
		top: var(--space-20);
		left: 50%;
		transform: translateX(-50%);
		z-index: 60;
		width: 90%;
		max-width: 500px;
	}

	.search-input {
		width: 100%;
		padding: var(--space-3) var(--space-4);
		background: rgba(10, 15, 30, 0.95);
		border: 1px solid rgba(120, 160, 255, 0.3);
		border-radius: var(--radius-lg);
		color: rgba(200, 220, 255, 0.9);
		font-size: var(--text-base);
		backdrop-filter: blur(15px);
	}

	.search-input:focus {
		outline: none;
		border-color: rgba(140, 180, 255, 0.5);
		box-shadow: 0 0 30px rgba(120, 160, 255, 0.2);
	}

	/* Detail panel */
	.detail-panel {
		position: fixed;
		right: 0;
		top: 0;
		bottom: 0;
		width: 400px;
		background: rgba(5, 10, 20, 0.95);
		border-left: 1px solid rgba(120, 160, 255, 0.2);
		z-index: 70;
		overflow-y: auto;
		backdrop-filter: blur(20px);
		animation: slide-in 0.3s ease-out;
	}

	@keyframes slide-in {
		from { transform: translateX(100%); }
		to { transform: translateX(0); }
	}

	.detail-close {
		position: absolute;
		top: var(--space-4);
		right: var(--space-4);
		width: 32px;
		height: 32px;
		background: rgba(20, 30, 50, 0.6);
		border: 1px solid rgba(120, 160, 255, 0.2);
		border-radius: 50%;
		color: rgba(180, 200, 255, 0.7);
		cursor: pointer;
		transition: all 0.3s ease;
		display: flex;
		align-items: center;
		justify-content: center;
	}

	.detail-close:hover {
		background: rgba(30, 45, 70, 0.8);
		border-color: rgba(120, 160, 255, 0.4);
	}

	.detail-content {
		padding: var(--space-8) var(--space-6);
	}

	.detail-header {
		margin-bottom: var(--space-6);
	}

	.detail-header h3 {
		font-size: var(--text-xl);
		color: rgba(200, 220, 255, 0.9);
		margin-bottom: var(--space-2);
	}

	.detail-date,
	.detail-type {
		font-size: var(--text-sm);
		color: rgba(120, 160, 255, 0.6);
		font-family: var(--font-mono);
	}

	.detail-body {
		margin-bottom: var(--space-6);
		line-height: 1.6;
		color: rgba(180, 200, 255, 0.8);
	}

	.detail-meta {
		display: flex;
		flex-direction: column;
		gap: var(--space-2);
		font-size: var(--text-sm);
		color: rgba(120, 160, 255, 0.5);
		font-family: var(--font-mono);
	}
</style>
