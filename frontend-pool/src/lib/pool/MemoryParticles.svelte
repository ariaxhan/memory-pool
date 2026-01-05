<script lang="ts">
	import { T } from '@threlte/core';
	import type { PoolMemory } from '$lib/api/transforms';

	let { memories = [] }: { memories?: PoolMemory[] } = $props();

	function getColor(toxicity: number): string {
		const r = 255;
		const g = Math.round(255 * (1 - toxicity * 0.7));
		const b = Math.round(255 * (1 - toxicity * 0.8));
		return `rgb(${r},${g},${b})`;
	}
</script>

{#each memories as memory (memory.id)}
	<T.Mesh
		position={[memory.position.x * 2, -memory.position.z * 0.8, memory.position.y * 2]}
	>
		<T.SphereGeometry args={[memory.size * 0.5, 16, 16]} />
		<T.MeshStandardMaterial
			color={getColor(memory.toxicity)}
			emissive={getColor(memory.toxicity)}
			emissiveIntensity={memory.glow * 0.3}
		/>
	</T.Mesh>
{/each}
