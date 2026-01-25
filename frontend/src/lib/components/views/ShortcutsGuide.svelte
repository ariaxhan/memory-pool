<script lang="ts">
	import { views } from '$lib/state/views.svelte';

	let { visible = false, onclose }: { visible?: boolean; onclose?: () => void } = $props();

	const shortcuts = [
		{ section: 'Navigation', items: [
			{ keys: ['W'], desc: 'Water view (3D pool)' },
			{ keys: ['A'], desc: 'Atlas view (dashboard)' },
			{ keys: ['S'], desc: 'Scroll view (layered)' },
			{ keys: ['D'], desc: 'Depth view (gravity well)' },
			{ keys: ['Esc'], desc: 'Return to Atlas / close' },
		]},
		{ section: 'Actions', items: [
			{ keys: ['/'], desc: 'Search / oracle mode' },
			{ keys: ['?'], desc: 'Toggle this guide' },
			{ keys: ['R'], desc: 'Refresh data' },
			{ keys: ['C'], desc: 'Toggle currents (Water)' },
		]},
		{ section: 'Depth View', items: [
			{ keys: ['Arrow'], desc: 'Scroll pool (50px)' },
			{ keys: ['Shift', '+', 'Arrow'], desc: 'Fast scroll (200px)' },
			{ keys: ['/'], desc: 'Activate oracle' },
		]},
		{ section: 'Chat', items: [
			{ keys: ['Enter'], desc: 'Submit message' },
			{ keys: ['Shift', '+', 'Enter'], desc: 'New line' },
			{ keys: ['Tab'], desc: 'Select suggestion' },
		]},
		{ section: 'Mouse', items: [
			{ keys: ['Click'], desc: 'Select item' },
			{ keys: ['Scroll'], desc: 'Dive/rise (Water)' },
			{ keys: ['Hover'], desc: 'Preview item' },
		]},
	];

	// Easter egg hints based on unlocks
	let hints = $derived.by(() => {
		const h: string[] = [];
		if (!views.secretsUnlocked.includes('konami')) {
			h.push('Some sequences unlock secrets...');
		}
		if (!views.secretsUnlocked.includes('explorer')) {
			h.push('Visit all views to become an explorer');
		}
		if (!views.secretsUnlocked.includes('pool-whisper')) {
			h.push('The pool listens to certain words');
		}
		return h;
	});

	function handleKeydown(e: KeyboardEvent) {
		if (!visible) return;
		if (e.key === 'Escape' || e.key === '?') {
			e.preventDefault();
			onclose?.();
		}
	}
</script>

<svelte:window onkeydown={handleKeydown} />

{#if visible}
	<div class="shortcuts-overlay" onclick={onclose} role="dialog" aria-label="Keyboard shortcuts">
		<div class="shortcuts-panel" onclick={(e) => e.stopPropagation()}>
			<header class="shortcuts-header">
				<h2>Keyboard Shortcuts</h2>
				<button class="close-btn" onclick={onclose}>x</button>
			</header>

			<div class="shortcuts-grid">
				{#each shortcuts as section}
					<div class="shortcuts-section">
						<h3>{section.section}</h3>
						<ul>
							{#each section.items as shortcut}
								<li>
									<span class="keys">
										{#each shortcut.keys as key}
											<kbd>{key}</kbd>
										{/each}
									</span>
									<span class="desc">{shortcut.desc}</span>
								</li>
							{/each}
						</ul>
					</div>
				{/each}
			</div>

			{#if hints.length > 0}
				<div class="hints-section">
					<h4>Secrets</h4>
					<ul>
						{#each hints.slice(0, 2) as hint}
							<li>{hint}</li>
						{/each}
					</ul>
				</div>
			{/if}

			{#if views.secretsUnlocked.length > 0}
				<div class="unlocks-section">
					<h4>Unlocked</h4>
					<div class="unlocks">
						{#each views.secretsUnlocked as secret}
							<span class="unlock-badge">{secret}</span>
						{/each}
					</div>
				</div>
			{/if}

			<footer class="shortcuts-footer">
				<span>Press ? or Esc to close</span>
			</footer>
		</div>
	</div>
{/if}

<style>
	.shortcuts-overlay {
		position: fixed;
		inset: 0;
		background: rgba(0, 0, 0, 0.8);
		display: flex;
		align-items: center;
		justify-content: center;
		z-index: 2000;
		animation: fade-in 0.2s ease-out;
		backdrop-filter: blur(4px);
	}

	@keyframes fade-in {
		from { opacity: 0; }
		to { opacity: 1; }
	}

	.shortcuts-panel {
		background: rgba(10, 14, 20, 0.98);
		border: 1px solid var(--border-visible);
		border-radius: var(--radius-lg);
		padding: var(--space-6);
		max-width: 600px;
		max-height: 80vh;
		overflow-y: auto;
		animation: slide-up 0.3s ease-out;
	}

	@keyframes slide-up {
		from { opacity: 0; transform: translateY(20px); }
		to { opacity: 1; transform: translateY(0); }
	}

	.shortcuts-header {
		display: flex;
		justify-content: space-between;
		align-items: center;
		margin-bottom: var(--space-6);
		padding-bottom: var(--space-4);
		border-bottom: 1px solid var(--border-subtle);
	}

	.shortcuts-header h2 {
		font-size: var(--text-lg);
		font-weight: 500;
		color: var(--text-primary);
		margin: 0;
	}

	.close-btn {
		background: none;
		border: none;
		color: var(--text-ghost);
		font-size: var(--text-xl);
		cursor: pointer;
		padding: var(--space-1);
	}

	.close-btn:hover {
		color: var(--text-primary);
	}

	.shortcuts-grid {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
		gap: var(--space-6);
	}

	.shortcuts-section h3 {
		font-size: var(--text-sm);
		font-weight: 500;
		color: var(--glow-cyan);
		text-transform: uppercase;
		letter-spacing: 0.1em;
		margin: 0 0 var(--space-3) 0;
	}

	.shortcuts-section ul {
		list-style: none;
		padding: 0;
		margin: 0;
	}

	.shortcuts-section li {
		display: flex;
		align-items: center;
		gap: var(--space-3);
		padding: var(--space-2) 0;
		border-bottom: 1px solid var(--border-subtle);
	}

	.shortcuts-section li:last-child {
		border-bottom: none;
	}

	.keys {
		display: flex;
		gap: var(--space-1);
	}

	kbd {
		display: inline-block;
		padding: var(--space-1) var(--space-2);
		background: var(--surface-2);
		border: 1px solid var(--border-visible);
		border-radius: var(--radius-sm);
		font-family: var(--font-mono);
		font-size: var(--text-xs);
		color: var(--text-primary);
		min-width: 24px;
		text-align: center;
	}

	.desc {
		font-size: var(--text-sm);
		color: var(--text-secondary);
	}

	.hints-section, .unlocks-section {
		margin-top: var(--space-6);
		padding-top: var(--space-4);
		border-top: 1px solid var(--border-subtle);
	}

	.hints-section h4, .unlocks-section h4 {
		font-size: var(--text-xs);
		font-weight: 500;
		color: var(--text-muted);
		text-transform: uppercase;
		letter-spacing: 0.1em;
		margin: 0 0 var(--space-2) 0;
	}

	.hints-section ul {
		list-style: none;
		padding: 0;
		margin: 0;
	}

	.hints-section li {
		font-size: var(--text-xs);
		color: var(--text-ghost);
		font-style: italic;
		padding: var(--space-1) 0;
	}

	.unlocks {
		display: flex;
		gap: var(--space-2);
		flex-wrap: wrap;
	}

	.unlock-badge {
		padding: var(--space-1) var(--space-2);
		background: rgba(230, 169, 89, 0.2);
		border-radius: var(--radius-sm);
		font-size: var(--text-xs);
		color: var(--glow-amber);
		font-family: var(--font-mono);
	}

	.shortcuts-footer {
		margin-top: var(--space-6);
		padding-top: var(--space-4);
		border-top: 1px solid var(--border-subtle);
		text-align: center;
	}

	.shortcuts-footer span {
		font-size: var(--text-xs);
		color: var(--text-ghost);
	}
</style>
