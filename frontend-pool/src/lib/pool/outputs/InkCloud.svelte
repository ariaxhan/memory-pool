<script lang="ts">
	import { T, useTask } from '@threlte/core';
	import { pool } from '$lib/state/pool.svelte';
	import type { PoolOutput } from '$lib/api/transforms';

	let { output }: { output: PoolOutput } = $props();

	let drift = $state(0);
	let dispersion = $state(1);
	let isHovered = $state(false);
	const baseY = -5;

	const isSelected = $derived(pool.selectedId === output.id);

	const cloudParticles = Array.from({ length: 12 }, () => ({
		x: (Math.random() - 0.5) * 0.8,
		y: (Math.random() - 0.5) * 0.6,
		z: (Math.random() - 0.5) * 0.8,
		size: 0.2 + Math.random() * 0.3
	}));

	useTask((delta) => {
		drift += delta * 0.1;
		dispersion = 1 + Math.sin(Date.now() * 0.0005) * 0.2;
	});

	function handleClick() {
		pool.selectedId = isSelected ? null : output.id;
	}
</script>

<T.Group
	position={[output.position.x, baseY - drift * 0.5, output.position.z]}
	scale={isSelected ? 1.3 : isHovered ? 1.15 : 1}
	onclick={handleClick}
	onpointerenter={() => (isHovered = true)}
	onpointerleave={() => (isHovered = false)}
>
	{#each cloudParticles as p, i (i)}
		<T.Mesh position={[p.x * dispersion, p.y * dispersion, p.z * dispersion]}>
			<T.SphereGeometry args={[p.size * output.concentration, 8, 8]} />
			<T.MeshStandardMaterial
				color="#1a1025"
				emissive="#7c3aed"
				emissiveIntensity={isSelected ? 0.4 : isHovered ? 0.25 : 0.1}
				transparent
				opacity={isSelected ? 0.5 : 0.3}
			/>
		</T.Mesh>
	{/each}
</T.Group>
