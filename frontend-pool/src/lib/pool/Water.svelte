<script lang="ts">
	import { T } from '@threlte/core';
	import * as THREE from 'three';

	let { depth = 0 }: { depth?: number } = $props();

	const surfaceColor = '#1a365d';
	const deepColor = '#0a1628';

	let waterColor = $derived.by(() => {
		const surface = new THREE.Color(surfaceColor);
		const deep = new THREE.Color(deepColor);
		return surface.lerp(deep, depth);
	});

	let opacity = $derived(0.7 - depth * 0.2);
</script>

<T.Mesh rotation.x={-Math.PI / 2} position.y={0}>
	<T.PlaneGeometry args={[20, 20, 32, 32]} />
	<T.MeshStandardMaterial
		color={waterColor}
		transparent
		opacity={opacity}
		side={THREE.DoubleSide}
	/>
</T.Mesh>
