<script lang="ts">
	import { pool } from '$lib/state/pool.svelte';

	const depthDescriptions = [
		{ depth: 0, label: 'Surface', description: 'Recent memories float here' },
		{ depth: 0.3, label: 'Shallow Waters', description: 'Processing and integration' },
		{ depth: 0.6, label: 'Deep Waters', description: 'Older patterns emerge' },
		{ depth: 0.9, label: 'The Floor', description: 'Foundation and sediment' }
	];

	let { depth = 0 }: { depth?: number } = $props();

	const currentZone = $derived(
		depthDescriptions.reduce((prev, curr) =>
			Math.abs(curr.depth - depth) < Math.abs(prev.depth - depth) ? curr : prev
		)
	);
</script>

{#if pool.loading}
	<div class="loading-overlay">
		<div class="loading-content">
			<div class="ripple"></div>
			<p>Descending into the pool...</p>
		</div>
	</div>
{/if}

<div class="zone-indicator" class:visible={depth > 0.05}>
	<span class="zone-label">{currentZone.label}</span>
	<span class="zone-desc">{currentZone.description}</span>
</div>

<style>
	.loading-overlay {
		position: absolute;
		inset: 0;
		background: rgba(10, 22, 40, 0.9);
		display: flex;
		align-items: center;
		justify-content: center;
		z-index: 1000;
		animation: fadeIn 0.3s ease;
	}

	@keyframes fadeIn {
		from {
			opacity: 0;
		}
		to {
			opacity: 1;
		}
	}

	.loading-content {
		text-align: center;
		color: rgba(255, 255, 255, 0.7);
		font-family: monospace;
	}

	.ripple {
		width: 60px;
		height: 60px;
		border: 2px solid rgba(255, 255, 255, 0.3);
		border-radius: 50%;
		margin: 0 auto 1rem;
		animation: ripple 1.5s infinite;
	}

	@keyframes ripple {
		0% {
			transform: scale(0.8);
			opacity: 1;
		}
		100% {
			transform: scale(1.5);
			opacity: 0;
		}
	}

	.zone-indicator {
		position: absolute;
		top: 4rem;
		right: 1rem;
		text-align: right;
		opacity: 0;
		transition: opacity 0.3s;
		pointer-events: none;
	}

	.zone-indicator.visible {
		opacity: 1;
	}

	.zone-label {
		display: block;
		color: rgba(255, 255, 255, 0.6);
		font-size: 0.9rem;
		font-family: monospace;
	}

	.zone-desc {
		display: block;
		color: rgba(255, 255, 255, 0.3);
		font-size: 0.75rem;
		font-family: monospace;
	}
</style>
