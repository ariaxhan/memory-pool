<script lang="ts">
	import { T, useTask } from '@threlte/core';
	import { pool } from '$lib/state/pool.svelte';
	import type { PoolOutput } from '$lib/api/transforms';

	let { output }: { output: PoolOutput } = $props();

	let shimmer = $state(0.1);
	let isHovered = $state(false);
	const baseY = -8;

	const isSelected = $derived(pool.selectedId === output.id);

	useTask(() => {
		shimmer = 0.1 + Math.sin(Date.now() * 0.002) * 0.05;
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
	<T.Mesh rotation.y={output.position.x * 10}>
		<T.OctahedronGeometry args={[0.2 + output.concentration * 0.3, 0]} />
		<T.MeshStandardMaterial
			color="#f59e0b"
			emissive="#f59e0b"
			emissiveIntensity={isSelected ? shimmer * 3 : isHovered ? shimmer * 2 : shimmer}
			roughness={0.3}
			metalness={0.6}
		/>
	</T.Mesh>

	<T.Mesh position={[0.2, -0.1, 0.1]} rotation.z={0.3}>
		<T.OctahedronGeometry args={[0.1 + output.concentration * 0.1, 0]} />
		<T.MeshStandardMaterial color="#d97706" roughness={0.4} emissive="#d97706" emissiveIntensity={isSelected ? 0.2 : 0} />
	</T.Mesh>

	<T.Mesh position={[-0.15, -0.1, -0.2]} rotation.z={-0.4}>
		<T.OctahedronGeometry args={[0.08 + output.concentration * 0.08, 0]} />
		<T.MeshStandardMaterial color="#b45309" roughness={0.5} emissive="#b45309" emissiveIntensity={isSelected ? 0.15 : 0} />
	</T.Mesh>
</T.Group>
