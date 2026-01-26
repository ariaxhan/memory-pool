<script lang="ts">
	import { Canvas } from '@threlte/core';
	import SceneContent from './SceneContent.svelte';
	import type { PoolMemory, PoolOutput, Current } from './types';

	let {
		memories = [],
		outputs = [],
		depth = 0,
		cursorPosition = { x: 0, z: 0 },
		showCurrents = false,
		people = [],
		selectedId = null,
		onselect
	}: {
		memories?: PoolMemory[];
		outputs?: PoolOutput[];
		depth?: number;
		cursorPosition?: { x: number; z: number };
		showCurrents?: boolean;
		people?: string[];
		selectedId?: string | null;
		onselect?: (id: string | null) => void;
	} = $props();

	const currents: Current[] = $derived(
		people.map((person, i) => ({
			person,
			strength: 0.5 + Math.random() * 0.5,
			temperature: Math.random() * 2 - 1,
			sourcePosition: {
				x: Math.cos((i * Math.PI * 2) / Math.max(people.length, 1)) * 0.8,
				z: Math.sin((i * Math.PI * 2) / Math.max(people.length, 1)) * 0.8
			}
		}))
	);
</script>

<Canvas>
	<SceneContent
		{memories}
		{outputs}
		{depth}
		{cursorPosition}
		{showCurrents}
		{currents}
		{selectedId}
		{onselect}
	/>
</Canvas>
