<script lang="ts">
	import { T, useTask } from '@threlte/core';

	interface Current {
		person: string;
		strength: number;
		temperature: number;
		sourcePosition: { x: number; z: number };
	}

	let {
		currents = [],
		visible = false
	}: {
		currents?: Current[];
		visible?: boolean;
	} = $props();

	function generateFlowParticles(current: Current, count: number) {
		return Array.from({ length: count }, (_, i) => ({
			id: `${current.person}-${i}`,
			progress: Math.random(),
			offset: (Math.random() - 0.5) * 0.5
		}));
	}

	let time = $state(0);

	useTask((delta) => {
		time += delta * 0.5;
	});

	function getFlowPosition(
		current: Current,
		particle: { progress: number; offset: number }
	): { x: number; y: number; z: number } {
		const t = (particle.progress + time * 0.1 * current.strength) % 1;

		const startX = current.sourcePosition.x * 8;
		const startZ = current.sourcePosition.z * 8;
		const endX = 0;
		const endZ = 0;

		const x = startX + (endX - startX) * t + Math.sin(t * Math.PI) * particle.offset * 2;
		const z = startZ + (endZ - startZ) * t + Math.cos(t * Math.PI) * particle.offset * 2;
		const y = -2 - t * 4;

		return { x, y, z };
	}

	function getTemperatureColor(temp: number): string {
		if (temp < 0) {
			return `rgb(${Math.round(150 + temp * 50)}, ${Math.round(200 + temp * 50)}, 255)`;
		} else {
			return `rgb(255, ${Math.round(220 - temp * 70)}, ${Math.round(200 - temp * 100)})`;
		}
	}
</script>

{#if visible}
	{#each currents as current (current.person)}
		{@const particles = generateFlowParticles(current, Math.round(current.strength * 20))}
		{@const color = getTemperatureColor(current.temperature)}

		<T.Mesh position={[current.sourcePosition.x * 8, -1, current.sourcePosition.z * 8]}>
			<T.SphereGeometry args={[0.1, 8, 8]} />
			<T.MeshStandardMaterial {color} emissive={color} emissiveIntensity={0.5} />
		</T.Mesh>

		{#each particles as particle (particle.id)}
			{@const pos = getFlowPosition(current, particle)}
			<T.Mesh position={[pos.x, pos.y, pos.z]}>
				<T.SphereGeometry args={[0.02 * current.strength, 4, 4]} />
				<T.MeshStandardMaterial {color} transparent opacity={0.5} />
			</T.Mesh>
		{/each}
	{/each}
{/if}
