<script lang="ts">
	import { T, useTask } from '@threlte/core';
	import * as THREE from 'three';

	let {
		depth = 0,
		cursorPosition = { x: 0, z: 0 }
	}: {
		depth?: number;
		cursorPosition?: { x: number; z: number };
	} = $props();

	const waterUniforms = {
		uTime: { value: 0 },
		uDepth: { value: depth },
		uCursor: { value: new THREE.Vector2(0, 0) },
		uSurfaceColor: { value: new THREE.Color('#1a365d') },
		uDeepColor: { value: new THREE.Color('#0a1628') }
	};

	const vertexShader = `
		uniform float uTime;
		uniform vec2 uCursor;
		varying vec2 vUv;
		varying float vElevation;

		void main() {
			vUv = uv;

			vec3 pos = position;

			// Gentle waves
			float wave1 = sin(pos.x * 2.0 + uTime) * 0.05;
			float wave2 = sin(pos.y * 3.0 + uTime * 0.8) * 0.03;

			// Cursor ripple
			float dist = distance(pos.xy, uCursor * 10.0);
			float ripple = sin(dist * 3.0 - uTime * 5.0) * 0.1 * (1.0 / (dist + 1.0));

			pos.z += wave1 + wave2 + ripple;
			vElevation = pos.z;

			gl_Position = projectionMatrix * modelViewMatrix * vec4(pos, 1.0);
		}
	`;

	const fragmentShader = `
		uniform float uDepth;
		uniform vec3 uSurfaceColor;
		uniform vec3 uDeepColor;
		varying vec2 vUv;
		varying float vElevation;

		void main() {
			vec3 color = mix(uSurfaceColor, uDeepColor, uDepth);

			// Slight variation based on elevation
			color += vElevation * 0.5;

			// Fresnel-like edge effect
			float fresnel = pow(1.0 - abs(vUv.y - 0.5) * 2.0, 2.0);
			color += fresnel * 0.1;

			gl_FragColor = vec4(color, 0.7 - uDepth * 0.3);
		}
	`;

	let materialRef: THREE.ShaderMaterial | undefined;

	useTask((delta) => {
		if (materialRef) {
			materialRef.uniforms.uTime.value += delta;
			materialRef.uniforms.uDepth.value = depth;
			materialRef.uniforms.uCursor.value.set(cursorPosition.x, cursorPosition.z);
		}
	});

	$effect(() => {
		if (materialRef) {
			materialRef.uniforms.uDepth.value = depth;
		}
	});

	let causticsIntensity = $derived(0.1 * (1 - depth));
</script>

<T.Mesh rotation.x={-Math.PI / 2} position.y={0}>
	<T.PlaneGeometry args={[20, 20, 64, 64]} />
	<T.ShaderMaterial
		bind:ref={materialRef}
		uniforms={waterUniforms}
		vertexShader={vertexShader}
		fragmentShader={fragmentShader}
		transparent
		side={THREE.DoubleSide}
	/>
</T.Mesh>

<T.Mesh rotation.x={-Math.PI / 2} position.y={-8.4}>
	<T.PlaneGeometry args={[30, 30]} />
	<T.MeshStandardMaterial color="#0f172a" emissive="#1e3a5f" emissiveIntensity={causticsIntensity} />
</T.Mesh>
