<script lang="ts">
	import type { MemoryMatter } from '$lib/stores/matter';

	let {
		memory,
		x,
		y,
		z,
		mouseX,
		mouseY,
		selected = false,
		highlighted = false,
		dimmed = false,
		onclick
	}: {
		memory: MemoryMatter;
		x: number;
		y: number;
		z: number;
		mouseX: number;
		mouseY: number;
		selected?: boolean;
		highlighted?: boolean;
		dimmed?: boolean;
		onclick?: () => void;
	} = $props();

	// Calculate distance from mouse for proximity reveal
	let distance = $derived(Math.sqrt(Math.pow(mouseX - x, 2) + Math.pow(mouseY - y, 2)));
	let isNearby = $derived(distance < 150);
	let proximityIntensity = $derived(isNearby ? Math.max(0, 1 - distance / 150) : 0);

	// Extract a fragment of text (first ~50 chars)
	let fragmentText = $derived.by(() => {
		const text = memory.raw;
		if (text.length <= 50) return text;

		// Try to break at word boundary
		const truncated = text.slice(0, 50);
		const lastSpace = truncated.lastIndexOf(' ');
		return lastSpace > 30 ? truncated.slice(0, lastSpace) : truncated;
	});

	// Toxicity affects color tint
	let toxicityHue = $derived.by(() => {
		const tox = memory.toxicity || 0;
		if (tox >= 4) return 'high';
		if (tox >= 2) return 'medium';
		return 'low';
	});
</script>

<button
	class="fragment"
	class:nearby={isNearby}
	class:selected
	class:highlighted
	class:dimmed
	class:toxicity-high={toxicityHue === 'high'}
	class:toxicity-medium={toxicityHue === 'medium'}
	style:left="{x}px"
	style:top="{y}px"
	style:--proximity={proximityIntensity}
	style:--z-depth={z}
	{onclick}
>
	<span class="text">{fragmentText}</span>
	{#if selected || highlighted}
		<span class="glow"></span>
	{/if}
</button>

<style>
	.fragment {
		position: absolute;
		background: none;
		border: none;
		padding: var(--space-1) var(--space-2);
		font-family: var(--font-mono);
		font-size: var(--text-sm);
		color: rgba(58, 58, 58, calc(0.4 + var(--proximity) * 0.6));
		cursor: pointer;
		transition: color var(--duration-fast) var(--ease-water);
		max-width: 300px;
		text-align: left;
		white-space: nowrap;
		overflow: hidden;
		text-overflow: ellipsis;
	}

	.fragment:hover {
		color: rgba(228, 224, 214, 0.9);
	}

	.fragment.nearby {
		color: rgba(160, 154, 140, calc(0.5 + var(--proximity) * 0.5));
	}

	.fragment.selected {
		color: var(--glow-cyan);
		text-shadow: 0 0 10px var(--glow-cyan);
	}

	.fragment.highlighted {
		color: var(--glow-amber);
		text-shadow: 0 0 15px var(--glow-amber);
		animation: highlight-pulse 1s var(--ease-water) infinite;
	}

	.fragment.dimmed {
		opacity: 0.2;
	}

	.fragment.toxicity-high {
		color: rgba(232, 90, 90, calc(0.3 + var(--proximity) * 0.5));
	}

	.fragment.toxicity-high:hover,
	.fragment.toxicity-high.nearby {
		color: var(--glow-coral);
		text-shadow: 0 0 8px var(--glow-coral);
	}

	.fragment.toxicity-medium {
		color: rgba(230, 169, 89, calc(0.3 + var(--proximity) * 0.4));
	}

	.fragment.toxicity-medium:hover,
	.fragment.toxicity-medium.nearby {
		color: var(--glow-amber);
	}

	.text {
		position: relative;
		z-index: 1;
	}

	.glow {
		position: absolute;
		inset: -4px;
		background: radial-gradient(
			ellipse at center,
			rgba(92, 207, 230, 0.1) 0%,
			transparent 70%
		);
		border-radius: var(--radius-sm);
		z-index: 0;
		animation: glow-breathe 3s var(--ease-water) infinite;
	}

	.highlighted .glow {
		background: radial-gradient(
			ellipse at center,
			rgba(230, 169, 89, 0.15) 0%,
			transparent 70%
		);
	}

	@keyframes highlight-pulse {
		0%, 100% { opacity: 0.8; }
		50% { opacity: 1; }
	}

	@keyframes glow-breathe {
		0%, 100% { opacity: 0.5; transform: scale(1); }
		50% { opacity: 0.8; transform: scale(1.05); }
	}
</style>
