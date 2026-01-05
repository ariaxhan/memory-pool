<script lang="ts">
	import { views } from '$lib/state/views.svelte';
	import type { Snippet } from 'svelte';

	// View components passed as snippets
	let {
		atlas,
		water,
		scroll,
		depth
	}: {
		atlas: Snippet;
		water: Snippet;
		scroll: Snippet;
		depth: Snippet;
	} = $props();
</script>

<div class="view-container" class:fullscreen={views.isFullscreen} data-view={views.current}>
	{#if views.current === 'atlas'}
		<div class="view view-atlas" class:active={views.current === 'atlas'}>
			{@render atlas()}
		</div>
	{/if}

	{#if views.current === 'water'}
		<div class="view view-water" class:active={views.current === 'water'}>
			{@render water()}
		</div>
	{/if}

	{#if views.current === 'scroll'}
		<div class="view view-scroll" class:active={views.current === 'scroll'}>
			{@render scroll()}
		</div>
	{/if}

	{#if views.current === 'depth'}
		<div class="view view-depth" class:active={views.current === 'depth'}>
			{@render depth()}
		</div>
	{/if}
</div>

<style>
	.view-container {
		width: 100%;
		height: 100%;
		position: relative;
	}

	.view-container.fullscreen {
		position: fixed;
		inset: 0;
		z-index: 100;
	}

	.view {
		width: 100%;
		height: 100%;
		opacity: 0;
		animation: view-enter var(--duration-normal) var(--ease-out) forwards;
	}

	.view.active {
		opacity: 1;
	}

	@keyframes view-enter {
		from {
			opacity: 0;
			transform: scale(0.98);
		}
		to {
			opacity: 1;
			transform: scale(1);
		}
	}

	/* Atlas view has normal layout */
	.view-atlas {
		overflow: auto;
	}

	/* Fullscreen views fill the viewport */
	.view-water,
	.view-scroll,
	.view-depth {
		position: absolute;
		inset: 0;
		overflow: hidden;
	}
</style>
