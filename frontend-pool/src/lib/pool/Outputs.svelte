<script lang="ts">
	import LilyPad from './outputs/LilyPad.svelte';
	import Algae from './outputs/Algae.svelte';
	import InkCloud from './outputs/InkCloud.svelte';
	import Clay from './outputs/Clay.svelte';
	import type { PoolOutput } from '$lib/api/transforms';

	let { outputs = [] }: { outputs?: PoolOutput[] } = $props();

	const byType = $derived({
		medicine: outputs.filter((o) => o.type === 'medicine'),
		fuel: outputs.filter((o) => o.type === 'fuel'),
		toxin: outputs.filter((o) => o.type === 'toxin'),
		material: outputs.filter((o) => o.type === 'material')
	});
</script>

{#each byType.medicine as output (output.id)}
	<LilyPad {output} />
{/each}

{#each byType.fuel as output (output.id)}
	<Algae {output} />
{/each}

{#each byType.toxin as output (output.id)}
	<InkCloud {output} />
{/each}

{#each byType.material as output (output.id)}
	<Clay {output} />
{/each}
