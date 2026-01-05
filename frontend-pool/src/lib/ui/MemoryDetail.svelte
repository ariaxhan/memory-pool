<script lang="ts">
	import { pool } from '$lib/state/pool.svelte';

	function close() {
		pool.selectedId = null;
	}

	const layerColors: Record<string, string> = {
		work: '#3b82f6',
		self: '#8b5cf6',
		relational: '#ec4899',
		environmental: '#22c55e',
		financial: '#f59e0b'
	};

	const typeColors: Record<string, string> = {
		medicine: '#4ade80',
		fuel: '#ff6b00',
		toxin: '#7c3aed',
		material: '#f59e0b'
	};

	const typeLabels: Record<string, string> = {
		medicine: 'Healing Practice',
		fuel: 'Energy Source',
		toxin: 'Warning Pattern',
		material: 'Building Block'
	};
</script>

{#if pool.selectedMemory}
	{@const memory = pool.selectedMemory}
	<aside class="detail-panel">
		<button class="close-btn" onclick={close}>x</button>

		<div class="panel-type memory">memory</div>

		<div class="content">
			{#if memory.name}
				<h3 class="name">{memory.name}</h3>
			{/if}

			<p class="raw">{memory.raw}</p>

			<div class="meta">
				<div class="layers">
					{#each memory.layers as layer (layer)}
						<span class="layer-tag" style="background: {layerColors[layer] ?? '#666'}">
							{layer}
						</span>
					{/each}
				</div>

				<div class="metrics">
					<span class="metric">
						<span class="label">toxicity</span>
						<span
							class="value"
							style="color: hsl({(1 - memory.toxicity) * 120}, 70%, 50%)"
						>
							{Math.round(memory.toxicity * 100)}%
						</span>
					</span>
					<span class="metric">
						<span class="label">nutrient</span>
						<span class="value" style="color: hsl({memory.nutrient * 120}, 70%, 50%)">
							{Math.round(memory.nutrient * 100)}%
						</span>
					</span>
				</div>

				{#if memory.tags.length > 0}
					<div class="tags">
						{#each memory.tags as tag (tag)}
							<span class="tag">{tag}</span>
						{/each}
					</div>
				{/if}

				<div class="timestamp">
					{memory.timestamp.toLocaleDateString('en-US', {
						year: 'numeric',
						month: 'long',
						day: 'numeric'
					})}
				</div>

				<div class="decay-state">
					{memory.decayState}
				</div>
			</div>
		</div>
	</aside>
{:else if pool.selectedOutput}
	{@const output = pool.selectedOutput}
	<aside class="detail-panel output-panel">
		<button class="close-btn" onclick={close}>x</button>

		<div class="panel-type output" style="background: {typeColors[output.type] ?? '#666'}">
			{typeLabels[output.type] ?? output.type}
		</div>

		<div class="content">
			<h3 class="name">{output.label}</h3>

			<p class="description">{output.description}</p>

			<div class="application">
				<span class="application-label">Application</span>
				<p class="application-text">{output.application}</p>
			</div>

			<div class="meta">
				<div class="metrics">
					<span class="metric">
						<span class="label">concentration</span>
						<span class="value" style="color: {typeColors[output.type] ?? '#fff'}">
							{Math.round(output.concentration * 100)}%
						</span>
					</span>
				</div>

				{#if output.derivedFrom.length > 0}
					<div class="derived">
						<span class="derived-label">Derived from</span>
						<span class="derived-count">{output.derivedFrom.length} memories</span>
					</div>
				{/if}

				<div class="timestamp">
					Harvested {output.harvestDate.toLocaleDateString('en-US', {
						year: 'numeric',
						month: 'long',
						day: 'numeric'
					})}
				</div>
			</div>
		</div>
	</aside>
{/if}

<style>
	.detail-panel {
		position: absolute;
		right: 0;
		top: 0;
		bottom: 0;
		width: 360px;
		background: rgba(10, 22, 40, 0.95);
		border-left: 1px solid rgba(255, 255, 255, 0.1);
		padding: 2rem;
		overflow-y: auto;
		animation: slideIn 0.2s ease-out;
		z-index: 200;
	}

	@keyframes slideIn {
		from {
			transform: translateX(100%);
			opacity: 0;
		}
		to {
			transform: translateX(0);
			opacity: 1;
		}
	}

	.close-btn {
		position: absolute;
		top: 1rem;
		right: 1rem;
		background: none;
		border: none;
		color: rgba(255, 255, 255, 0.5);
		font-size: 1.5rem;
		cursor: pointer;
		width: 32px;
		height: 32px;
		display: flex;
		align-items: center;
		justify-content: center;
		border-radius: 4px;
	}

	.close-btn:hover {
		color: white;
		background: rgba(255, 255, 255, 0.1);
	}

	.panel-type {
		font-size: 0.7rem;
		text-transform: uppercase;
		letter-spacing: 0.1em;
		padding: 0.25rem 0.5rem;
		border-radius: 4px;
		display: inline-block;
		margin-bottom: 1rem;
	}

	.panel-type.memory {
		background: rgba(139, 92, 246, 0.3);
		color: #a78bfa;
	}

	.panel-type.output {
		color: white;
	}

	.name {
		color: rgba(255, 255, 255, 0.95);
		font-size: 1.1rem;
		margin: 0 0 1rem 0;
		font-weight: 500;
	}

	.raw,
	.description {
		color: rgba(255, 255, 255, 0.85);
		line-height: 1.7;
		margin-bottom: 1.5rem;
		font-size: 0.95rem;
	}

	.application {
		background: rgba(255, 255, 255, 0.05);
		padding: 1rem;
		border-radius: 8px;
		margin-bottom: 1.5rem;
	}

	.application-label {
		font-size: 0.7rem;
		text-transform: uppercase;
		letter-spacing: 0.1em;
		color: rgba(255, 255, 255, 0.4);
		display: block;
		margin-bottom: 0.5rem;
	}

	.application-text {
		color: rgba(255, 255, 255, 0.8);
		font-size: 0.9rem;
		margin: 0;
		line-height: 1.5;
	}

	.layers {
		display: flex;
		gap: 0.5rem;
		flex-wrap: wrap;
		margin-bottom: 1rem;
	}

	.layer-tag {
		padding: 0.25rem 0.75rem;
		border-radius: 1rem;
		font-size: 0.75rem;
		color: white;
	}

	.metrics {
		display: flex;
		gap: 1.5rem;
		margin-bottom: 1rem;
	}

	.metric {
		display: flex;
		flex-direction: column;
	}

	.label {
		font-size: 0.7rem;
		color: rgba(255, 255, 255, 0.4);
		text-transform: uppercase;
		letter-spacing: 0.05em;
	}

	.value {
		font-size: 1.2rem;
		font-weight: bold;
	}

	.tags {
		display: flex;
		gap: 0.5rem;
		flex-wrap: wrap;
		margin-bottom: 1rem;
	}

	.tag {
		color: rgba(255, 255, 255, 0.5);
		font-size: 0.8rem;
	}

	.tag::before {
		content: '#';
		opacity: 0.5;
	}

	.timestamp {
		font-size: 0.75rem;
		color: rgba(255, 255, 255, 0.3);
		margin-bottom: 0.5rem;
	}

	.decay-state {
		font-size: 0.7rem;
		color: rgba(255, 255, 255, 0.3);
		text-transform: uppercase;
		letter-spacing: 0.05em;
	}

	.derived {
		margin-bottom: 1rem;
	}

	.derived-label {
		font-size: 0.7rem;
		color: rgba(255, 255, 255, 0.4);
		text-transform: uppercase;
		letter-spacing: 0.05em;
		display: block;
		margin-bottom: 0.25rem;
	}

	.derived-count {
		color: rgba(255, 255, 255, 0.6);
		font-size: 0.85rem;
	}
</style>
