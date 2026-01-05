CRITICAL CONTEXT DUMP: SVELTE 5 + THRELTE 8 (Jan 2025)

SVELTE 5 RUNES (MANDATORY PATTERNS)typescript// ❌ OLD (Svelte 4 stores)
import { writable } from 'svelte/store';
const count = writable(0);
$count; // auto-subscribe with $

// ✅ NEW (Svelte 5 runes)
let count = $state(0);           // reactive state
let doubled = $derived(count * 2); // computed
$effect(() => { /* side effects */ });

// ✅ Global state in .svelte.ts files
// src/lib/state/example.svelte.ts
let _value = $state(0);
export const store = {
  get value() { return _value; },
  set value(v) { _value = v; },
  increment() { _value++; }
};Key changes:

$state() replaces let for reactive variables
$derived() replaces $: reactive declarations
$effect() replaces $: side effects and onMount for browser-only code
$props() replaces export let for component props
Files must be .svelte.ts or .svelte.js to use runes outside components
Event handlers: onclick={handler} not on:click={handler}
THRELTE 8 (Released Jan 20, 2025)bashnpm install three @threlte/core @threlte/extras @types/threesvelte<!-- Basic scene structure -->
<script>
  import { Canvas } from '@threlte/core';
  import { T } from '@threlte/core';
</script>

<Canvas>
  <T.PerspectiveCamera makeDefault position={[0, 5, 10]} />
  <T.AmbientLight intensity={0.5} />
  <T.DirectionalLight position={[10, 10, 5]} />
  
  <T.Mesh position.y={1}>
    <T.BoxGeometry args={[1, 1, 1]} />
    <T.MeshStandardMaterial color="hotpink" />
  </T.Mesh>
</Canvas>Threlte 8 specifics:

<T> component wraps ALL Three.js objects declaratively
Props like position.x={5} work (dot notation)
Events: onclick, onpointerenter, etc. (Svelte 5 style)
useTask() for animation loops
useThrelte() for renderer/scene/camera access
Fully Svelte 5 runes compatible
THREE.JS RENDERER DECISIONUse WebGLRenderer (default). WebGPU is not production-ready.Threlte uses WebGL by default. Don't override this.