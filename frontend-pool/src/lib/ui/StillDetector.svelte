<script lang="ts">
	import { pool } from '$lib/state/pool.svelte';

	let stillTimeout: ReturnType<typeof setTimeout>;
	const STILL_THRESHOLD = 2000;

	function handleActivity() {
		pool.isStill = false;

		clearTimeout(stillTimeout);
		stillTimeout = setTimeout(() => {
			pool.isStill = true;
		}, STILL_THRESHOLD);
	}

	$effect(() => {
		stillTimeout = setTimeout(() => {
			pool.isStill = true;
		}, STILL_THRESHOLD);

		return () => clearTimeout(stillTimeout);
	});
</script>

<svelte:window
	onmousemove={handleActivity}
	onkeydown={handleActivity}
	onwheel={handleActivity}
	onclick={handleActivity}
/>
