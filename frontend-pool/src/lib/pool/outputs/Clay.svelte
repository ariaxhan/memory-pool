<script lang="ts">
	import { T, useTask } from '@threlte/core';
	import type { PoolOutput } from '$lib/api/transforms';

	let { output }: { output: PoolOutput } = $props();

	let shimmer = $state(0.1);
	const baseY = -8;

	useTask(() => {
		shimmer = 0.1 + Math.sin(Date.now() * 0.002) * 0.05;
	});
</script>

<T.Group position={[output.position.x, baseY, output.position.z]}>
	<T.Mesh rotation.y={output.position.x * 10}>
		<T.OctahedronGeometry args={[0.2 + output.concentration * 0.3, 0]} />
		<T.MeshStandardMaterial
			color="#f59e0b"
			emissive="#f59e0b"
			emissiveIntensity={shimmer}
			roughness={0.3}
			metalness={0.6}
		/>
	</T.Mesh>

	<T.Mesh position={[0.2, -0.1, 0.1]} rotation.z={0.3}>
		<T.OctahedronGeometry args={[0.1 + output.concentration * 0.1, 0]} />
		<T.MeshStandardMaterial color="#d97706" roughness={0.4} />
	</T.Mesh>

	<T.Mesh position={[-0.15, -0.1, -0.2]} rotation.z={-0.4}>
		<T.OctahedronGeometry args={[0.08 + output.concentration * 0.08, 0]} />
		<T.MeshStandardMaterial color="#b45309" roughness={0.5} />
	</T.Mesh>
</T.Group>
