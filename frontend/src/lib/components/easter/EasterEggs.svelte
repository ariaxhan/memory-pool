<script lang="ts">
	import { onMount, onDestroy } from 'svelte';
	import { views } from '$lib/state/views.svelte';

	// Matrix rain effect
	let matrixCanvas: HTMLCanvasElement;
	let matrixCtx: CanvasRenderingContext2D | null;
	let matrixAnimationFrame: number;
	let matrixActive = $state(false);
	let matrixDrops: number[] = [];

	// Pool whispers
	let whisperText = $state('');
	let whisperVisible = $state(false);
	let whisperTimeout: ReturnType<typeof setTimeout>;

	// Cursor effects
	let cursorMode = $state<'normal' | 'dive' | 'ancient'>('normal');

	// Time-based triggers
	let currentHour = $state(new Date().getHours());

	const WHISPERS = [
		'The water remembers...',
		'Patterns emerge from the depths',
		'What you seek is seeking you',
		'The pool stirs',
		'Fragments align',
		'Time flows differently here',
		'The bacteria whisper secrets',
		'Synthesis is patience',
		'Memory is eternal',
		'The void has eyes',
		'Deeper still...',
		'Something watches from below'
	];

	const MIDNIGHT_WHISPERS = [
		'The witching hour begins',
		'Night reveals what day conceals',
		'The pool is most honest at midnight',
		'Ancient patterns surface in darkness'
	];

	// Matrix rain effect
	function initMatrix() {
		if (!matrixCanvas) return;

		matrixCanvas.width = window.innerWidth;
		matrixCanvas.height = window.innerHeight;
		matrixCtx = matrixCanvas.getContext('2d');

		const columns = Math.floor(matrixCanvas.width / 20);
		matrixDrops = [];
		for (let i = 0; i < columns; i++) {
			matrixDrops[i] = Math.random() * -100;
		}
	}

	function drawMatrix() {
		if (!matrixCtx || !matrixCanvas || !matrixActive) return;

		matrixCtx.fillStyle = 'rgba(10, 10, 10, 0.05)';
		matrixCtx.fillRect(0, 0, matrixCanvas.width, matrixCanvas.height);

		matrixCtx.fillStyle = '#5ccfe6';
		matrixCtx.font = '15px monospace';

		const chars = 'SYNTHESISPOOLMEMORYMATTERABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789';

		for (let i = 0; i < matrixDrops.length; i++) {
			const char = chars[Math.floor(Math.random() * chars.length)];
			matrixCtx.fillText(char, i * 20, matrixDrops[i] * 20);

			if (matrixDrops[i] * 20 > matrixCanvas.height && Math.random() > 0.975) {
				matrixDrops[i] = 0;
			}
			matrixDrops[i]++;
		}

		matrixAnimationFrame = requestAnimationFrame(drawMatrix);
	}

	function toggleMatrix() {
		matrixActive = !matrixActive;
		if (matrixActive) {
			initMatrix();
			drawMatrix();
			console.log('%c[MATRIX] Reality distortion field active', 'color: #5ccfe6;');
		} else {
			if (matrixAnimationFrame) {
				cancelAnimationFrame(matrixAnimationFrame);
			}
		}
	}

	function showWhisper() {
		// Choose whisper based on time
		const pool = currentHour === 0 || currentHour === 12
			? MIDNIGHT_WHISPERS
			: WHISPERS;

		whisperText = pool[Math.floor(Math.random() * pool.length)];
		whisperVisible = true;

		clearTimeout(whisperTimeout);
		whisperTimeout = setTimeout(() => {
			whisperVisible = false;
		}, 4000);
	}

	function handleKeydown(e: KeyboardEvent) {
		// Secret: typing "matrix" activates matrix mode
		if (views.checkPattern('matrix')) {
			toggleMatrix();
			views.unlockSecret('matrix');
			return;
		}

		// Secret: typing "void" triggers whisper
		if (views.checkPattern('void')) {
			showWhisper();
			views.unlockSecret('void-voice');
			return;
		}

		// Secret: ctrl+shift+d for "dive" cursor
		if (e.ctrlKey && e.shiftKey && e.key === 'D') {
			cursorMode = cursorMode === 'dive' ? 'normal' : 'dive';
			views.unlockSecret('dive-cursor');
			console.log('%c[CURSOR] Dive mode ' + (cursorMode === 'dive' ? 'enabled' : 'disabled'),
				'color: #41b5a0;');
		}

		// Secret: ctrl+shift+a for "ancient" cursor
		if (e.ctrlKey && e.shiftKey && e.key === 'A') {
			cursorMode = cursorMode === 'ancient' ? 'normal' : 'ancient';
			views.unlockSecret('ancient-cursor');
			console.log('%c[CURSOR] Ancient mode ' + (cursorMode === 'ancient' ? 'enabled' : 'disabled'),
				'color: #9d7cd8;');
		}
	}

	// Random whispers (very rarely)
	let whisperInterval: ReturnType<typeof setInterval>;

	onMount(() => {
		// Time-based checks
		setInterval(() => {
			currentHour = new Date().getHours();

			// Midnight mode
			if (currentHour === 0 && !views.secretsUnlocked.includes('midnight')) {
				views.unlockSecret('midnight');
				console.log('%c[MIDNIGHT] The pool awakens differently at this hour...',
					'color: #9d7cd8; font-weight: bold;');
			}

			// 3 AM (the witching hour)
			if (currentHour === 3 && !views.secretsUnlocked.includes('witching-hour')) {
				views.unlockSecret('witching-hour');
				console.log('%c[3:00 AM] Something stirs in the depths...',
					'color: #e85a5a; font-weight: bold;');
				showWhisper();
			}
		}, 60000);

		// Random whispers (1 in 300 chance per second = roughly every 5 minutes)
		whisperInterval = setInterval(() => {
			if (Math.random() < 0.003 && views.secretsUnlocked.length > 2) {
				showWhisper();
			}
		}, 1000);

		// Easter egg: right-click 5 times in 2 seconds
		let rightClicks = 0;
		let rightClickTimer: ReturnType<typeof setTimeout>;

		document.addEventListener('contextmenu', () => {
			rightClicks++;
			clearTimeout(rightClickTimer);

			if (rightClicks >= 5) {
				views.unlockSecret('right-click-fury');
				console.log('%c[SECRET] You seem impatient. The pool notices.',
					'color: #e6a959;');
				rightClicks = 0;
			}

			rightClickTimer = setTimeout(() => {
				rightClicks = 0;
			}, 2000);
		});
	});

	onDestroy(() => {
		if (matrixAnimationFrame) {
			cancelAnimationFrame(matrixAnimationFrame);
		}
		clearTimeout(whisperTimeout);
		clearInterval(whisperInterval);
	});
</script>

<svelte:window onkeydown={handleKeydown} />

<!-- Matrix rain overlay -->
{#if matrixActive}
	<canvas bind:this={matrixCanvas} class="matrix-canvas"></canvas>
{/if}

<!-- Pool whispers -->
{#if whisperVisible}
	<div class="whisper" class:visible={whisperVisible}>
		<span class="whisper-text">{whisperText}</span>
	</div>
{/if}

<!-- Cursor mode -->
<div class="cursor-mode" data-cursor={cursorMode}></div>

<style>
	.matrix-canvas {
		position: fixed;
		inset: 0;
		z-index: 9999;
		pointer-events: none;
	}

	.whisper {
		position: fixed;
		bottom: 20%;
		left: 50%;
		transform: translateX(-50%);
		z-index: 9998;
		opacity: 0;
		transition: opacity 1s var(--ease-water);
		pointer-events: none;
	}

	.whisper.visible {
		opacity: 1;
	}

	.whisper-text {
		font-family: var(--font-mono);
		font-size: var(--text-sm);
		color: var(--text-ghost);
		font-style: italic;
		text-shadow: 0 0 10px rgba(92, 207, 230, 0.3);
		animation: whisper-drift 4s var(--ease-water);
	}

	@keyframes whisper-drift {
		0% {
			opacity: 0;
			transform: translateY(10px);
		}
		15% {
			opacity: 1;
			transform: translateY(0);
		}
		85% {
			opacity: 1;
			transform: translateY(-5px);
		}
		100% {
			opacity: 0;
			transform: translateY(-15px);
		}
	}

	/* Cursor modes - applied via data attribute on body */
	:global([data-cursor="dive"]) {
		cursor: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='24' height='24' viewBox='0 0 24 24'%3E%3Cpath fill='%235ccfe6' d='M12 2L8 10h8l-4-8zm0 20l4-8H8l4 8z'/%3E%3C/svg%3E") 12 12, crosshair;
	}

	:global([data-cursor="ancient"]) {
		cursor: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='24' height='24' viewBox='0 0 24 24'%3E%3Ccircle cx='12' cy='12' r='10' fill='none' stroke='%239d7cd8' stroke-width='2'/%3E%3Ccircle cx='12' cy='12' r='3' fill='%239d7cd8'/%3E%3C/svg%3E") 12 12, pointer;
	}

	.cursor-mode {
		display: none;
	}
</style>
