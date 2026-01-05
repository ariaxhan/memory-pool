<script lang="ts">
	import { Canvas, T } from '@threlte/core';
	import { OrbitControls } from '@threlte/extras';
	import Water from './Water.svelte';
	import MemoryParticles from './MemoryParticles.svelte';
	import type { PoolMemory, PoolOutput } from '$lib/api/transforms';

	let { memories = [], outputs = [], depth = 0 }: {
		memories?: PoolMemory[];
		outputs?: PoolOutput[];
		depth?: number
	} = $props();

	let cameraY = $derived(5 - depth * 4);
	let cameraZ = $derived(10 - depth * 5);
	let fogFar = $derived(20 - depth * 10);
</script>

<Canvas>
	<T.PerspectiveCamera
		makeDefault
		position={[0, cameraY, cameraZ]}
		fov={60}
	/>

	<OrbitControls enableDamping />

	<T.AmbientLight intensity={0.3} />
	<T.DirectionalLight position={[5, 10, 5]} intensity={0.8} />

	<Water {depth} />

	<MemoryParticles {memories} />

	<T.Fog attach="fog" args={['#0a1628', 5, fogFar]} />
</Canvas>
