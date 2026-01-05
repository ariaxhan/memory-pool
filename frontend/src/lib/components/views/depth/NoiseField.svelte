<script lang="ts">
	import { onMount, onDestroy } from 'svelte';

	let {
		width,
		height,
		scrollX,
		scrollY,
		mouseX,
		mouseY,
		intensity = 0.5
	}: {
		width: number;
		height: number;
		scrollX: number;
		scrollY: number;
		mouseX: number;
		mouseY: number;
		intensity?: number;
	} = $props();

	let canvas: HTMLCanvasElement;
	let ctx: CanvasRenderingContext2D | null;
	let animationFrame: number;
	let time = 0;

	// Noise characters - the bacteria
	const NOISE_CHARS = '░▒▓█▀▄▌▐■□▪▫●○◐◑◒◓';
	const CHAR_SIZE = 14;

	function draw() {
		if (!ctx || !canvas) return;

		const { width: cw, height: ch } = canvas;

		// Clear
		ctx.fillStyle = '#0a0a0a';
		ctx.fillRect(0, 0, cw, ch);

		// Set font
		ctx.font = `${CHAR_SIZE}px monospace`;
		ctx.textBaseline = 'top';

		// Calculate visible grid
		const cols = Math.ceil(cw / CHAR_SIZE) + 2;
		const rows = Math.ceil(ch / CHAR_SIZE) + 2;

		const offsetX = scrollX % CHAR_SIZE;
		const offsetY = scrollY % CHAR_SIZE;

		// Draw noise grid
		for (let row = 0; row < rows; row++) {
			for (let col = 0; col < cols; col++) {
				const worldX = scrollX + col * CHAR_SIZE;
				const worldY = scrollY + row * CHAR_SIZE;

				// Perlin-like noise using sin
				const noise = Math.sin(worldX * 0.01 + time * 0.5) *
				              Math.cos(worldY * 0.01 + time * 0.3) *
				              Math.sin((worldX + worldY) * 0.005 + time * 0.2);

				// Mouse proximity effect - clear space around cursor
				const screenX = col * CHAR_SIZE - offsetX;
				const screenY = row * CHAR_SIZE - offsetY;
				const distToMouse = Math.sqrt(
					Math.pow(mouseX - screenX, 2) +
					Math.pow(mouseY - screenY, 2)
				);
				const mouseEffect = Math.max(0, 1 - distToMouse / 100);

				// Combine factors
				const densityThreshold = 0.3 + intensity * 0.4 - mouseEffect * 0.5;

				if (Math.abs(noise) > densityThreshold) {
					// Pick character based on noise value
					const charIndex = Math.floor((noise + 1) * NOISE_CHARS.length / 2) % NOISE_CHARS.length;
					const char = NOISE_CHARS[charIndex];

					// Color based on noise depth
					const brightness = Math.floor(20 + Math.abs(noise) * 25);
					const alpha = 0.3 + Math.abs(noise) * 0.4 - mouseEffect * 0.3;

					ctx.fillStyle = `rgba(${brightness}, ${brightness}, ${brightness + 5}, ${Math.max(0, alpha)})`;
					ctx.fillText(char, screenX, screenY);
				}
			}
		}

		// Occasional bright bacteria (synthesis indicator)
		if (Math.random() < 0.02 * intensity) {
			const sparkX = Math.random() * cw;
			const sparkY = Math.random() * ch;
			ctx.fillStyle = 'rgba(92, 207, 230, 0.6)';
			ctx.fillText('*', sparkX, sparkY);
		}

		time += 0.016; // ~60fps
		animationFrame = requestAnimationFrame(draw);
	}

	onMount(() => {
		ctx = canvas.getContext('2d');
		draw();
	});

	onDestroy(() => {
		if (animationFrame) {
			cancelAnimationFrame(animationFrame);
		}
	});

	// Handle resize
	function handleResize() {
		if (canvas) {
			canvas.width = window.innerWidth;
			canvas.height = window.innerHeight;
		}
	}
</script>

<svelte:window onresize={handleResize} />

<canvas
	bind:this={canvas}
	width={typeof window !== 'undefined' ? window.innerWidth : 1920}
	height={typeof window !== 'undefined' ? window.innerHeight : 1080}
	class="noise-field"
></canvas>

<style>
	.noise-field {
		position: absolute;
		top: 0;
		left: 0;
		width: 100%;
		height: 100%;
		pointer-events: none;
	}
</style>
