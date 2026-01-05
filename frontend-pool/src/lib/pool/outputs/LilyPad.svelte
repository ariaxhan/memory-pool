<script lang="ts">
	import { T, useTask } from '@threlte/core';
	import { pool } from '$lib/state/pool.svelte';
	import type { PoolOutput } from '$lib/api/transforms';

	let { output }: { output: PoolOutput } = $props();

	let bobOffset = $state(0);
	let isHovered = $state(false);
	const baseY = 0.05;

	const isSelected = $derived(pool.selectedId === output.id);

	useTask(() => {
		bobOffset = Math.sin(Date.now() * 0.001 + output.position.x) * 0.05;
	});

	function handleClick() {
		pool.selectedId = isSelected ? null : output.id;
	}
</script>

<T.Group
	position={[output.position.x, baseY + bobOffset, output.position.z]}
	scale={isSelected ? 1.3 : isHovered ? 1.15 : 1}
	onclick={handleClick}
	onpointerenter={() => (isHovered = true)}
	onpointerleave={() => (isHovered = false)}
>
	<T.Mesh rotation.x={-Math.PI / 2}>
		<T.CircleGeometry args={[0.3 + output.concentration * 0.4, 32]} />
		<T.MeshStandardMaterial
			color="#4ade80"
			emissive="#4ade80"
			emissiveIntensity={isSelected ? 0.6 : isHovered ? 0.4 : 0.2}
			side={2}
		/>
	</T.Mesh>

	<T.Mesh position.y={0.05}>
		<T.SphereGeometry args={[0.08, 8, 8]} />
		<T.MeshStandardMaterial color="#fef3c7" emissive="#fef3c7" emissiveIntensity={isSelected ? 0.5 : 0.1} />
	</T.Mesh>
</T.Group>
