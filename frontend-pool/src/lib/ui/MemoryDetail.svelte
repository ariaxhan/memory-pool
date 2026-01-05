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
</script>

{#if pool.selectedMemory}
	{@const memory = pool.selectedMemory}
	<aside class="memory-detail">
		<button class="close-btn" onclick={close}>x</button>

		<div class="content">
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
					{memory.timestamp.toLocaleDateString()}
				</div>
			</div>
		</div>
	</aside>
{/if}

<style>
	.memory-detail {
		position: absolute;
		right: 0;
		top: 0;
		bottom: 0;
		width: 320px;
		background: rgba(10, 22, 40, 0.95);
		border-left: 1px solid rgba(255, 255, 255, 0.1);
		padding: 2rem;
		overflow-y: auto;
		animation: slideIn 0.2s ease-out;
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
	}

	.close-btn:hover {
		color: white;
	}

	.raw {
		color: rgba(255, 255, 255, 0.9);
		line-height: 1.6;
		margin-bottom: 1.5rem;
		font-size: 0.95rem;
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
	}
</style>
