<script lang="ts">
	import { T } from '@threlte/core';
	import type { PoolMemory } from './types';

	let {
		memories = [],
		selectedId = null,
		onselect
	}: {
		memories?: PoolMemory[];
		selectedId?: string | null;
		onselect?: (id: string | null) => void;
	} = $props();

	let hoveredId = $state<string | null>(null);

	function handleClick(memory: PoolMemory) {
		if (onselect) {
			onselect(selectedId === memory.id ? null : memory.id);
		}
	}

	function getColor(toxicity: number): string {
		const r = 255;
		const g = Math.round(255 * (1 - toxicity * 0.7));
		const b = Math.round(255 * (1 - toxicity * 0.8));
		return `rgb(${r},${g},${b})`;
	}
</script>

{#each memories as memory (memory.id)}
	{@const isSelected = selectedId === memory.id}
	{@const isHovered = hoveredId === memory.id}
	{@const scale = isSelected ? 1.5 : isHovered ? 1.2 : 1}

	<T.Mesh
		position={[memory.position.x * 2, -memory.position.z * 0.8, memory.position.y * 2]}
		scale={scale}
		onclick={() => handleClick(memory)}
		onpointerenter={() => (hoveredId = memory.id)}
		onpointerleave={() => (hoveredId = null)}
	>
		<T.SphereGeometry args={[memory.size * 0.5, 16, 16]} />
		<T.MeshStandardMaterial
			color={getColor(memory.toxicity)}
			emissive={getColor(memory.toxicity)}
			emissiveIntensity={isSelected ? 0.8 : isHovered ? 0.5 : memory.glow * 0.3}
		/>
	</T.Mesh>
{/each}
