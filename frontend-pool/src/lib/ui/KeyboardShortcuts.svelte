<script lang="ts">
	import { pool } from '$lib/state/pool.svelte';

	let {
		onToggleCurrents = () => {},
		onRefresh = () => {}
	}: {
		onToggleCurrents?: () => void;
		onRefresh?: () => void;
	} = $props();

	function handleKeydown(e: KeyboardEvent) {
		// Ignore if user is typing in input
		if (e.target instanceof HTMLInputElement || e.target instanceof HTMLTextAreaElement) {
			return;
		}

		switch (e.key) {
			case 'c':
				onToggleCurrents();
				break;
			case 'r':
				onRefresh();
				break;
			case 'Escape':
				pool.selectedId = null;
				pool.isOracleActive = false;
				pool.isFeedActive = false;
				pool.isStill = false;
				break;
			case '?':
				console.log('Shortcuts: /=ask oracle, type=feed, c=currents, r=refresh, esc=close, arrows=depth');
				break;
			case 'ArrowUp':
				e.preventDefault();
				pool.viewDepth = Math.max(0, pool.viewDepth - 0.1);
				break;
			case 'ArrowDown':
				e.preventDefault();
				pool.viewDepth = Math.min(1, pool.viewDepth + 0.1);
				break;
		}
	}
</script>

<svelte:window onkeydown={handleKeydown} />
