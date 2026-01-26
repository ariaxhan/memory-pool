<script lang="ts">
	import { onMount } from 'svelte';
	import { pool } from '$lib/state/pool.svelte';
	import { api } from '$lib/api/client';
	import Scene from './pool3d/Scene.svelte';
	import type { PoolMemory, PoolOutput } from './pool3d/types';

	let cursorPosition = $state({ x: 0, z: 0 });
	let showCurrents = $state(false);
	let loading = $state(true);
	let error = $state<string | null>(null);
	let memories = $state<PoolMemory[]>([]);
	let outputs = $state<PoolOutput[]>([]);
	let people = $state<string[]>([]);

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

			// Transform matter to PoolMemory format
			memories = matterData.map((m: any) => ({
				id: m.id,
				raw: m.raw,
				preview: m.raw.slice(0, 100),
				timestamp: new Date(m.timestamp_actual),
				layers: m.layers.split('|').filter((l: string) => l.trim()),
				tags: m.tags ? m.tags.split(',').filter((t: string) => t.trim()) : [],
				toxicity: m.toxicity / 5, // normalize to 0-1
				nutrient: m.nutrient_density / 5, // normalize to 0-1
				decayState: m.decay_state,
				position: {
					x: (Math.random() - 0.5) * 8,
					y: (Math.random() - 0.5) * 2,
					z: -Math.random() * 5 - 1
				},
				size: 0.08 + Math.random() * 0.04,
				glow: m.nutrient_density / 5,
				name: m.name,
				linkedIds: m.linked_matter ? m.linked_matter.split(',').filter((id: string) => id.trim()) : []
			}));

			// Transform synthesis to PoolOutput format
			outputs = synthesisData.map((s: any) => ({
				id: s.id,
				type: s.type,
				label: s.label,
				description: s.description,
				application: s.application || '',
				derivedFrom: s.derived_from ? s.derived_from.split(',').filter((id: string) => id.trim()) : [],
				concentration: s.concentration / 5, // normalize to 0-1
				harvestDate: new Date(s.harvest_date),
				position: {
					x: (Math.random() - 0.5) * 6,
					y: s.type === 'medicine' ? 0.5 : s.type === 'fuel' ? -1 : s.type === 'toxin' ? -2 : -3.5,
					z: (Math.random() - 0.5) * 6
				},
				size: 0.15 + (s.concentration / 5) * 0.1,
				glow: s.concentration / 5
			}));

			people = peopleData.people.map((p: any) => p.name);
		} catch (e) {
			error = e instanceof Error ? e.message : 'Failed to load pool data';
			console.error('Pool data load error:', e);
		} finally {
			loading = false;
		}
	}

	function handleWheel(e: WheelEvent) {
		e.preventDefault();
		pool.depth = Math.max(0, Math.min(1, pool.depth + e.deltaY * 0.001));
	}

	function handleMouseMove(e: MouseEvent) {
		cursorPosition.x = (e.clientX / window.innerWidth) * 2 - 1;
		cursorPosition.z = (e.clientY / window.innerHeight) * 2 - 1;
	}

	function handleKeydown(e: KeyboardEvent) {
		// Don't intercept if in input
		if (e.target instanceof HTMLInputElement || e.target instanceof HTMLTextAreaElement) {
			return;
		}

		switch (e.key) {
			case 'c':
				showCurrents = !showCurrents;
				break;
			case 'r':
				loadData();
				break;
			case 'ArrowUp':
				e.preventDefault();
				pool.depth = Math.max(0, pool.depth - 0.1);
				break;
			case 'ArrowDown':
				e.preventDefault();
				pool.depth = Math.min(1, pool.depth + 0.1);
				break;
		}
	}

	function handleSelect(id: string | null) {
		pool.selectedId = id;
	}

	let selectedMemory = $derived(
		pool.selectedId ? memories.find(m => m.id === pool.selectedId) : null
	);

	onMount(() => {
		loadData();
	});
</script>

<svelte:window onwheel={handleWheel} onmousemove={handleMouseMove} onkeydown={handleKeydown} />

<div class="water-view">
	{#if loading}
		<div class="loading">
			<div class="loading-pulse"></div>
			<span>Pool awakening...</span>
		</div>
	{:else if error}
		<div class="error">
			<p>{error}</p>
			<button onclick={loadData}>Retry</button>
		</div>
	{:else}
		<Scene
			{memories}
			{outputs}
			depth={pool.depth}
			{cursorPosition}
			{showCurrents}
			{people}
			selectedId={pool.selectedId}
			onselect={handleSelect}
		/>

		<div class="controls">
			<button
				class="control-btn"
				class:active={showCurrents}
				onclick={() => showCurrents = !showCurrents}
				title="Toggle relationship currents (c)"
			>
				currents
			</button>
			<button class="control-btn" onclick={loadData} title="Refresh pool data (r)">
				refresh
			</button>
		</div>

		<div class="depth-indicator">
			<span class="depth-value">{Math.round(pool.depth * 100)}%</span>
		</div>

		<div class="stats">
			<span>{memories.length} memories</span>
			<span>{outputs.length} outputs</span>
		</div>

		<!-- Detail Panel -->
		{#if selectedMemory}
			<aside class="detail-panel animate-slide-in">
				<div class="panel-header">
					<span class="panel-title">Memory Detail</span>
					<button class="close-btn" onclick={() => handleSelect(null)} title="Close (Esc)">
						✕
					</button>
				</div>
				<div class="panel-content">
					<div class="detail-id mono">{selectedMemory.id}</div>
					<div class="detail-timestamp">{selectedMemory.timestamp.toLocaleString()}</div>

					<div class="detail-text">{selectedMemory.raw}</div>

					<div class="detail-section">
						<label>Layers</label>
						<div class="detail-tags">
							{#each selectedMemory.layers as layer}
								<span class="tag">{layer}</span>
							{/each}
						</div>
					</div>

					{#if selectedMemory.tags.length > 0}
						<div class="detail-section">
							<label>Tags</label>
							<div class="detail-tags">
								{#each selectedMemory.tags as tag}
									<span class="tag tag-cyan">{tag}</span>
								{/each}
							</div>
						</div>
					{/if}

					<div class="detail-section">
						<label>Metrics</label>
						<div class="metrics">
							<div class="metric">
								<span class="metric-label">Toxicity</span>
								<div class="metric-bar">
									<div class="metric-fill toxicity" style="width: {selectedMemory.toxicity * 100}%"></div>
								</div>
								<span class="metric-value">{Math.round(selectedMemory.toxicity * 5)}/5</span>
							</div>
							<div class="metric">
								<span class="metric-label">Nutrient</span>
								<div class="metric-bar">
									<div class="metric-fill nutrient" style="width: {selectedMemory.nutrient * 100}%"></div>
								</div>
								<span class="metric-value">{Math.round(selectedMemory.nutrient * 5)}/5</span>
							</div>
						</div>
					</div>

					{#if selectedMemory.name}
						<div class="detail-section">
							<label>Name</label>
							<div class="detail-name">{selectedMemory.name}</div>
						</div>
					{/if}

					<div class="detail-section">
						<label>Decay State</label>
						<div class="detail-value">{selectedMemory.decayState}</div>
					</div>
				</div>
			</aside>
		{/if}
	{/if}
</div>

<style>
	.water-view {
		position: absolute;
		inset: 0;
		background: #0a1628;
		overflow: hidden;
	}

	.loading,
	.error {
		position: absolute;
		inset: 0;
		display: flex;
		flex-direction: column;
		align-items: center;
		justify-content: center;
		gap: var(--space-4);
		color: var(--text-secondary);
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
		0%, 100% {
			transform: scale(1);
			opacity: 0.3;
		}
		50% {
			transform: scale(1.2);
			opacity: 0.6;
		}
	}

	.error p {
		color: var(--glow-coral);
		margin-bottom: var(--space-4);
	}

	.error button {
		padding: var(--space-2) var(--space-4);
		background: var(--surface-2);
		border: 1px solid var(--border-visible);
		border-radius: var(--radius-md);
		color: var(--text-primary);
		cursor: pointer;
		transition: all var(--duration-fast) var(--ease-water);
	}

	.error button:hover {
		background: var(--surface-3);
		border-color: var(--glow-cyan);
	}

	.controls {
		position: absolute;
		bottom: var(--space-4);
		left: var(--space-4);
		display: flex;
		gap: var(--space-2);
		z-index: 10;
	}

	.control-btn {
		background: rgba(8, 11, 16, 0.8);
		border: 1px solid var(--border-subtle);
		padding: var(--space-2) var(--space-3);
		color: var(--text-secondary);
		border-radius: var(--radius-sm);
		cursor: pointer;
		font-size: var(--text-sm);
		font-family: var(--font-mono);
		transition: all var(--duration-fast) var(--ease-water);
		backdrop-filter: blur(8px);
	}

	.control-btn:hover {
		background: rgba(8, 11, 16, 0.95);
		color: var(--text-primary);
		border-color: var(--border-visible);
	}

	.control-btn.active {
		background: rgba(92, 207, 230, 0.15);
		color: var(--glow-cyan);
		border-color: var(--glow-cyan);
	}

	.depth-indicator {
		position: absolute;
		bottom: var(--space-4);
		right: var(--space-4);
		color: var(--text-ghost);
		font-size: var(--text-sm);
		font-family: var(--font-mono);
		z-index: 10;
	}

	.depth-value {
		font-size: var(--text-lg);
		color: var(--text-secondary);
	}

	.stats {
		position: absolute;
		top: var(--space-4);
		left: var(--space-4);
		display: flex;
		gap: var(--space-3);
		color: var(--text-ghost);
		font-size: var(--text-xs);
		font-family: var(--font-mono);
		z-index: 10;
	}

	.stats span {
		padding: var(--space-1) var(--space-2);
		background: rgba(8, 11, 16, 0.6);
		border-radius: var(--radius-sm);
		backdrop-filter: blur(4px);
	}

	.detail-panel {
		position: absolute;
		right: 0;
		top: 0;
		bottom: 0;
		width: 400px;
		background: rgba(8, 11, 16, 0.95);
		border-left: 1px solid var(--border-visible);
		display: flex;
		flex-direction: column;
		z-index: 20;
		backdrop-filter: blur(12px);
	}

	@keyframes slide-in {
		from {
			transform: translateX(100%);
		}
		to {
			transform: translateX(0);
		}
	}

	.animate-slide-in {
		animation: slide-in 0.3s var(--ease-water);
	}

	.panel-header {
		display: flex;
		justify-content: space-between;
		align-items: center;
		padding: var(--space-4);
		border-bottom: 1px solid var(--border-subtle);
	}

	.panel-title {
		font-size: var(--text-sm);
		font-weight: 500;
		text-transform: uppercase;
		letter-spacing: var(--tracking-wide);
		color: var(--text-secondary);
	}

	.close-btn {
		width: 32px;
		height: 32px;
		display: flex;
		align-items: center;
		justify-content: center;
		background: var(--surface-1);
		border: 1px solid var(--border-subtle);
		border-radius: var(--radius-sm);
		color: var(--text-secondary);
		cursor: pointer;
		transition: all var(--duration-fast) var(--ease-water);
	}

	.close-btn:hover {
		background: var(--surface-2);
		color: var(--text-primary);
		border-color: var(--border-visible);
	}

	.panel-content {
		flex: 1;
		overflow-y: auto;
		padding: var(--space-4);
		display: flex;
		flex-direction: column;
		gap: var(--space-4);
	}

	.detail-id {
		font-size: var(--text-xs);
		color: var(--glow-cyan);
		letter-spacing: var(--tracking-wide);
	}

	.detail-timestamp {
		font-size: var(--text-xs);
		color: var(--text-muted);
		margin-top: calc(var(--space-1) * -1);
	}

	.detail-text {
		font-size: var(--text-sm);
		line-height: 1.6;
		color: var(--text-primary);
		padding: var(--space-3);
		background: rgba(0, 0, 0, 0.3);
		border-radius: var(--radius-md);
		border-left: 2px solid var(--glow-cyan);
	}

	.detail-section {
		display: flex;
		flex-direction: column;
		gap: var(--space-2);
	}

	.detail-section label {
		font-size: var(--text-xs);
		text-transform: uppercase;
		letter-spacing: var(--tracking-wide);
		color: var(--text-secondary);
	}

	.detail-tags {
		display: flex;
		flex-wrap: wrap;
		gap: var(--space-2);
	}

	.tag {
		padding: var(--space-1) var(--space-2);
		background: var(--surface-2);
		border: 1px solid var(--border-subtle);
		border-radius: var(--radius-sm);
		font-size: var(--text-xs);
		color: var(--text-primary);
		text-transform: capitalize;
	}

	.tag-cyan {
		background: rgba(92, 207, 230, 0.1);
		border-color: rgba(92, 207, 230, 0.3);
		color: var(--glow-cyan);
	}

	.metrics {
		display: flex;
		flex-direction: column;
		gap: var(--space-3);
	}

	.metric {
		display: grid;
		grid-template-columns: 70px 1fr 50px;
		align-items: center;
		gap: var(--space-2);
	}

	.metric-label {
		font-size: var(--text-xs);
		color: var(--text-secondary);
	}

	.metric-bar {
		height: 6px;
		background: var(--surface-2);
		border-radius: 3px;
		overflow: hidden;
	}

	.metric-fill {
		height: 100%;
		transition: width var(--duration-normal) var(--ease-water);
	}

	.metric-fill.toxicity {
		background: linear-gradient(90deg, var(--glow-amber), var(--glow-coral));
	}

	.metric-fill.nutrient {
		background: linear-gradient(90deg, var(--glow-teal), var(--glow-cyan));
	}

	.metric-value {
		font-size: var(--text-xs);
		color: var(--text-primary);
		text-align: right;
		font-family: var(--font-mono);
	}

	.detail-name {
		font-size: var(--text-sm);
		color: var(--glow-amber);
		font-style: italic;
	}

	.detail-value {
		font-size: var(--text-sm);
		color: var(--text-primary);
		text-transform: capitalize;
	}

	@media (max-width: 768px) {
		.detail-panel {
			width: 100%;
		}
	}
</style>
