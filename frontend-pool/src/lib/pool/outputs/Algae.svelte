<script lang="ts">
	import { T, useTask } from '@threlte/core';
	import { pool } from '$lib/state/pool.svelte';
	import type { PoolOutput } from '$lib/api/transforms';

	let { output }: { output: PoolOutput } = $props();

	let pulseIntensity = $state(0.5);
	let isHovered = $state(false);
	const baseY = -4;

	const isSelected = $derived(pool.selectedId === output.id);

	const particles = Array.from({ length: 8 }, () => ({
		x: (Math.random() - 0.5) * 0.5,
		y: (Math.random() - 0.5) * 0.3,
		z: (Math.random() - 0.5) * 0.5,
		size: 0.03 + Math.random() * 0.05
	}));

	useTask(() => {
		pulseIntensity = 0.3 + Math.sin(Date.now() * 0.003) * 0.4;
	});

	function handleClick() {
		pool.selectedId = isSelected ? null : output.id;
	}
</script>

<T.Group
	position={[output.position.x, baseY, output.position.z]}
	scale={isSelected ? 1.3 : isHovered ? 1.15 : 1}
	onclick={handleClick}
	onpointerenter={() => (isHovered = true)}
	onpointerleave={() => (isHovered = false)}
>
	{#each particles as p, i (i)}
		<T.Mesh position={[p.x, p.y, p.z]}>
			<T.SphereGeometry args={[p.size * (1 + output.concentration), 8, 8]} />
			<T.MeshStandardMaterial
				color="#ff6b00"
				emissive="#ff6b00"
				emissiveIntensity={isSelected ? pulseIntensity * 1.5 : isHovered ? pulseIntensity * 1.2 : pulseIntensity}
				transparent
				opacity={0.8}
			/>
		</T.Mesh>
	{/each}

	<T.PointLight
		color="#ff6b00"
		intensity={output.concentration * pulseIntensity * (isSelected ? 3 : 2)}
		distance={3}
	/>
</T.Group>
