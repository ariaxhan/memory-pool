<script lang="ts">
	import { T, useTask } from '@threlte/core';
	import type { PoolOutput } from '$lib/api/transforms';

	let { output }: { output: PoolOutput } = $props();

	let drift = $state(0);
	let dispersion = $state(1);
	const baseY = -5;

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
</script>

<T.Group position={[output.position.x, baseY - drift * 0.5, output.position.z]}>
	{#each cloudParticles as p, i (i)}
		<T.Mesh position={[p.x * dispersion, p.y * dispersion, p.z * dispersion]}>
			<T.SphereGeometry args={[p.size * output.concentration, 8, 8]} />
			<T.MeshStandardMaterial
				color="#1a1025"
				emissive="#7c3aed"
				emissiveIntensity={0.1}
				transparent
				opacity={0.3}
			/>
		</T.Mesh>
	{/each}
</T.Group>
