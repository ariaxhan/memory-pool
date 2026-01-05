<script lang="ts">
	import { onMount, onDestroy } from 'svelte';
	import { views, VIEW_INFO, type ViewMode } from '$lib/state/views.svelte';

	let showHint = $state(true);
	let hintTimeout: ReturnType<typeof setTimeout>;
	let tickInterval: ReturnType<typeof setInterval>;
	let isHovered = $state(false);
	let lastView = $state(views.current);

	// Track if mouse is in the trigger zone (bottom center)
	let isInTriggerZone = $state(false);

	function handleKeydown(e: KeyboardEvent) {
		const handled = views.handleKeydown(e);
		if (handled) {
			// Flash the hint when view changes
			showHint = true;
			clearTimeout(hintTimeout);
			hintTimeout = setTimeout(() => {
				if (!isHovered && !isInTriggerZone) showHint = false;
			}, 3000);
		}
	}

	function handleMouseMove(e: MouseEvent) {
		// Only show if mouse is in the trigger zone: bottom 80px, center 300px
		const windowWidth = window.innerWidth;
		const windowHeight = window.innerHeight;

		const inBottomZone = e.clientY > windowHeight - 80;
		const inCenterZone = Math.abs(e.clientX - windowWidth / 2) < 150;

		const wasInZone = isInTriggerZone;
		isInTriggerZone = inBottomZone && inCenterZone;

		// Only trigger show when entering the zone, not on every move
		if (isInTriggerZone && !wasInZone) {
			showHint = true;
			clearTimeout(hintTimeout);
		}

		// Hide when leaving the zone (after delay)
		if (!isInTriggerZone && wasInZone && !isHovered) {
			clearTimeout(hintTimeout);
			hintTimeout = setTimeout(() => {
				if (!isHovered && !isInTriggerZone) showHint = false;
			}, 1000);
		}
	}

	// Watch for view changes
	$effect(() => {
		if (views.current !== lastView) {
			lastView = views.current;
			showHint = true;
			clearTimeout(hintTimeout);
			hintTimeout = setTimeout(() => {
				if (!isHovered && !isInTriggerZone) showHint = false;
			}, 3000);
		}
	});

	onMount(() => {
		// Hide hint after initial display
		hintTimeout = setTimeout(() => {
			showHint = false;
		}, 4000);

		// Time tracking for easter eggs
		tickInterval = setInterval(() => {
			views.tick();
		}, 1000);

		// Easter egg: initial console message
		console.log('%c[SYNTHESIS POOL] initialized', 'color: #5ccfe6; font-weight: bold;');
		console.log('%cNavigate: W=Water A=Atlas S=Scroll D=Depth', 'color: #a09a8c;');
		console.log('%cSecrets await those who explore...', 'color: #454240; font-style: italic;');
	});

	onDestroy(() => {
		clearTimeout(hintTimeout);
		clearInterval(tickInterval);
	});

	const viewKeys: ViewMode[] = ['water', 'atlas', 'scroll', 'depth'];
</script>

<svelte:window onkeydown={handleKeydown} onmousemove={handleMouseMove} />

<!-- WASD Navigation Hint -->
<div
	class="view-switcher"
	class:visible={showHint || isHovered}
	class:transitioning={views.isTransitioning}
	onmouseenter={() => isHovered = true}
	onmouseleave={() => isHovered = false}
	role="navigation"
	aria-label="View navigation"
>
	<div class="wasd-grid">
		{#each viewKeys as view}
			{@const info = VIEW_INFO[view]}
			<button
				class="key"
				class:active={views.current === view}
				class:w={view === 'water'}
				class:a={view === 'atlas'}
				class:s={view === 'scroll'}
				class:d={view === 'depth'}
				onclick={() => views.navigate(view)}
				title={`${info.name}: ${info.description}`}
			>
				<span class="key-letter">{info.key}</span>
				<span class="key-label">{info.name}</span>
			</button>
		{/each}
	</div>

	{#if views.konamiUnlocked}
		<div class="secret-indicator" title="Konami code activated">
			<span class="pulse"></span>
		</div>
	{/if}
</div>

<!-- View transition overlay -->
{#if views.isTransitioning}
	<div class="transition-overlay">
		<div class="transition-ripple"></div>
	</div>
{/if}

<style>
	.view-switcher {
		position: fixed;
		bottom: var(--space-6);
		left: 50%;
		transform: translateX(-50%);
		z-index: 1000;
		opacity: 0;
		transition: opacity var(--duration-normal) var(--ease-water);
		pointer-events: none;
	}

	.view-switcher.visible {
		opacity: 1;
		pointer-events: auto;
	}

	.wasd-grid {
		display: grid;
		grid-template-areas:
			". w ."
			"a s d";
		grid-template-columns: repeat(3, 48px);
		grid-template-rows: repeat(2, 48px);
		gap: var(--space-1);
		background: rgba(8, 11, 16, 0.9);
		padding: var(--space-2);
		border-radius: var(--radius-lg);
		border: 1px solid var(--border-subtle);
		backdrop-filter: blur(8px);
	}

	.key {
		display: flex;
		flex-direction: column;
		align-items: center;
		justify-content: center;
		gap: 2px;
		background: var(--surface-1);
		border: 1px solid var(--border-subtle);
		border-radius: var(--radius-md);
		cursor: pointer;
		transition: all var(--duration-fast) var(--ease-water);
		color: var(--text-secondary);
		font-family: var(--font-mono);
	}

	.key.w { grid-area: w; }
	.key.a { grid-area: a; }
	.key.s { grid-area: s; }
	.key.d { grid-area: d; }

	.key:hover {
		background: var(--surface-2);
		border-color: var(--border-visible);
		color: var(--text-primary);
	}

	.key.active {
		background: var(--surface-3);
		border-color: var(--glow-cyan);
		color: var(--glow-cyan);
		box-shadow: 0 0 12px -2px var(--glow-cyan);
	}

	.key-letter {
		font-size: var(--text-lg);
		font-weight: 500;
		line-height: 1;
	}

	.key-label {
		font-size: 8px;
		text-transform: uppercase;
		letter-spacing: 0.05em;
		opacity: 0.7;
	}

	.secret-indicator {
		position: absolute;
		top: -4px;
		right: -4px;
		width: 12px;
		height: 12px;
	}

	.pulse {
		display: block;
		width: 100%;
		height: 100%;
		background: var(--glow-amber);
		border-radius: 50%;
		animation: secret-pulse 2s var(--ease-water) infinite;
	}

	@keyframes secret-pulse {
		0%, 100% {
			opacity: 0.5;
			transform: scale(1);
		}
		50% {
			opacity: 1;
			transform: scale(1.2);
		}
	}

	.transition-overlay {
		position: fixed;
		inset: 0;
		z-index: 999;
		pointer-events: none;
		display: flex;
		align-items: center;
		justify-content: center;
	}

	.transition-ripple {
		width: 100px;
		height: 100px;
		border-radius: 50%;
		background: radial-gradient(
			circle,
			rgba(92, 207, 230, 0.3) 0%,
			transparent 70%
		);
		animation: view-ripple 500ms var(--ease-out) forwards;
	}

	@keyframes view-ripple {
		0% {
			transform: scale(0);
			opacity: 1;
		}
		100% {
			transform: scale(30);
			opacity: 0;
		}
	}

	.transitioning .wasd-grid {
		animation: hint-shake 200ms var(--ease-water);
	}

	@keyframes hint-shake {
		0%, 100% { transform: translateX(0); }
		25% { transform: translateX(-2px); }
		75% { transform: translateX(2px); }
	}
</style>
