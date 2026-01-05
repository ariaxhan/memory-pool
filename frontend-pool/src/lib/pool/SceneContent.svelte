<script lang="ts">
	import { T } from '@threlte/core';
	import { OrbitControls, interactivity } from '@threlte/extras';
	import Water from './Water.svelte';
	import MemoryParticles from './MemoryParticles.svelte';
	import Outputs from './Outputs.svelte';
	import Currents from './Currents.svelte';
	import type { PoolMemory, PoolOutput } from '$lib/api/transforms';

	let {
		memories = [],
		outputs = [],
		depth = 0,
		cursorPosition = { x: 0, z: 0 },
		showCurrents = false,
		currents = []
	}: {
		memories?: PoolMemory[];
		outputs?: PoolOutput[];
		depth?: number;
		cursorPosition?: { x: number; z: number };
		showCurrents?: boolean;
		currents?: Array<{
			person: string;
			strength: number;
			temperature: number;
			sourcePosition: { x: number; z: number };
		}>;
	} = $props();

	let cameraY = $derived(5 - depth * 8);
	let cameraZ = $derived(10 - depth * 5);
	let fogFar = $derived(25 - depth * 15);
	let ambientIntensity = $derived(0.2 + (1 - depth) * 0.2);

	// Enable interactivity for pointer events - must be called inside Canvas child
	interactivity();
</script>

<T.PerspectiveCamera makeDefault position={[0, cameraY, cameraZ]} fov={60}>
	<OrbitControls enableDamping enablePan={false} maxPolarAngle={Math.PI / 2} />
</T.PerspectiveCamera>

<T.AmbientLight intensity={ambientIntensity} />
<T.DirectionalLight position={[5, 10, 5]} intensity={0.6} />

<T.Mesh rotation.x={-Math.PI / 2} position.y={-8.5}>
	<T.PlaneGeometry args={[30, 30]} />
	<T.MeshStandardMaterial color="#0f172a" />
</T.Mesh>

<Water {depth} {cursorPosition} />
<MemoryParticles {memories} />
<Outputs {outputs} />
<Currents {currents} visible={showCurrents} />

<T.Fog attach="fog" args={['#0a1628', 5, fogFar]} />
