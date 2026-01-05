<script lang="ts">
	import '../app.css';

	let { children } = $props();
</script>

<svelte:head>
	<title>Synthesis Pool</title>
</svelte:head>

{@render children()}

