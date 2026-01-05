<script lang="ts">
	import { T, useTask } from '@threlte/core';
	import type { PoolOutput } from '$lib/api/transforms';

	let { output }: { output: PoolOutput } = $props();

	let bobOffset = $state(0);
	const baseY = 0.05;

	useTask(() => {
		bobOffset = Math.sin(Date.now() * 0.001 + output.position.x) * 0.05;
	});
</script>

<T.Group position={[output.position.x, baseY + bobOffset, output.position.z]}>
	<T.Mesh rotation.x={-Math.PI / 2}>
		<T.CircleGeometry args={[0.3 + output.concentration * 0.4, 32]} />
		<T.MeshStandardMaterial
			color="#4ade80"
			emissive="#4ade80"
			emissiveIntensity={0.2}
			side={2}
		/>
	</T.Mesh>

	<T.Mesh position.y={0.05}>
		<T.SphereGeometry args={[0.08, 8, 8]} />
		<T.MeshStandardMaterial color="#fef3c7" />
	</T.Mesh>
</T.Group>
