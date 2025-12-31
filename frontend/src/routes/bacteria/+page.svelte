<script lang="ts">
	import { onMount, onDestroy } from 'svelte';

	// Types
	interface Opportunity {
		matter_ids: string[];
		score: number;
		size: number;
		avg_toxicity: number;
		avg_nutrient: number;
		suggested_type: string;
		shared_tags: number;
		preview: string;
	}

	interface SynthesisResult {
		synthesis_id: string;
		matter_ids: string[];
		type: string;
		label: string;
	}

	// State
	let opportunities: Opportunity[] = [];
	let synthesizing = false;
	let synthesisResults: SynthesisResult[] = [];
	let errors: any[] = [];
	let currentlyProcessing: string[] = [];
	let bacteriaActive = false;
	let statusMessage = 'Bacteria dormant';
	let discoveryCount = 0;

	// Discover opportunities
	async function discover() {
		statusMessage = 'Scanning pool...';
		try {
			const resp = await fetch('/api/bacteria/discover?limit=50');
			const data = await resp.json();
			opportunities = data.opportunities || [];
			discoveryCount = opportunities.length;
			statusMessage = `${opportunities.length} clusters discovered`;
		} catch (e) {
			statusMessage = `Discovery failed: ${e}`;
		}
	}

	// Synthesize a single opportunity
	async function synthesizeOne(opp: Opportunity) {
		currentlyProcessing = opp.matter_ids;
		statusMessage = `Metabolizing ${opp.matter_ids.join(', ')}`;

		try {
			const resp = await fetch('/api/bacteria/synthesize', {
				method: 'POST',
				headers: { 'Content-Type': 'application/json' },
				body: JSON.stringify({ matter_ids: opp.matter_ids })
			});

			const data = await resp.json();

			if (data.success) {
				synthesisResults = [
					{
						synthesis_id: data.synthesis_id,
						matter_ids: opp.matter_ids,
						type: data.synthesis.type,
						label: data.synthesis.label
					},
					...synthesisResults
				];
				statusMessage = `${data.synthesis_id} synthesized`;

				// Remove this opportunity
				opportunities = opportunities.filter((o) => o !== opp);
				discoveryCount = opportunities.length;
			}
		} catch (e: any) {
			errors = [{ matter_ids: opp.matter_ids, error: e.message }, ...errors];
			statusMessage = `Synthesis failed`;
		} finally {
			currentlyProcessing = [];
		}
	}

	// Activate bacteria - continuous synthesis mode
	async function activateBacteria() {
		bacteriaActive = true;
		statusMessage = 'Bacteria active';

		// Discover initial opportunities
		await discover();

		// Process opportunities one by one
		while (bacteriaActive && opportunities.length > 0) {
			const opp = opportunities[0];
			await synthesizeOne(opp);

			// Small delay between syntheses
			await new Promise((resolve) => setTimeout(resolve, 2000));
		}

		if (bacteriaActive) {
			statusMessage = 'Pool metabolized';
			bacteriaActive = false;
		}
	}

	// Deactivate bacteria
	function deactivateBacteria() {
		bacteriaActive = false;
		statusMessage = 'Bacteria paused';
	}

	// Initialize
	onMount(async () => {
		await discover();
	});

	// Helper functions
	function getTypeColor(type: string): string {
		switch (type) {
			case 'medicine':
				return 'type-medicine';
			case 'material':
				return 'type-material';
			case 'fuel':
				return 'type-fuel';
			case 'toxin':
				return 'type-toxin';
			default:
				return 'type-unknown';
		}
	}
</script>

<div class="bacteria-lab">
	<!-- Header -->
	<header class="header">
		<div class="header-content">
			<h1 class="title">Bacteria Lab</h1>
			<p class="subtitle">Autonomous synthesis discovery</p>
		</div>

		<div class="status-bar" class:active={bacteriaActive}>
			<div class="status-indicator">
				<span class="status-dot" class:pulsing={bacteriaActive}></span>
				<span class="status-text">{statusMessage}</span>
			</div>

			<div class="controls">
				{#if !bacteriaActive}
					<button class="btn-primary" onclick={activateBacteria} disabled={opportunities.length === 0}>
						Activate ({discoveryCount})
					</button>
					<button class="btn-secondary" onclick={discover}>Scan</button>
				{:else}
					<button class="btn-warning" onclick={deactivateBacteria}>Pause</button>
				{/if}
			</div>
		</div>
	</header>

	<!-- Grid Layout -->
	<div class="grid">
		<!-- Opportunities Panel -->
		<div class="panel">
			<div class="panel-header">
				<h2 class="panel-title">Clusters</h2>
				<span class="panel-count mono">{opportunities.length}</span>
			</div>

			<div class="panel-content">
				{#if opportunities.length === 0}
					<div class="empty-state">
						<p>No synthesis opportunities</p>
						<p class="hint">All matter has been processed</p>
					</div>
				{:else}
					<div class="list">
						{#each opportunities.slice(0, 20) as opp}
							<div class="cluster-card">
								<div class="cluster-header">
									<div class="cluster-meta">
										<span class="meta-item mono">{opp.size} entries</span>
										<span class="meta-item">Score {opp.score.toFixed(1)}</span>
									</div>
									<span class={`type-badge ${getTypeColor(opp.suggested_type)}`}>
										{opp.suggested_type}
									</span>
								</div>

								<div class="cluster-ids mono">{opp.matter_ids.join(', ')}</div>

								<div class="cluster-stats">
									<div class="stat">
										<span class="stat-label">Toxicity</span>
										<span class="stat-value">{opp.avg_toxicity.toFixed(1)}</span>
									</div>
									<div class="stat">
										<span class="stat-label">Nutrient</span>
										<span class="stat-value">{opp.avg_nutrient.toFixed(1)}</span>
									</div>
									<div class="stat">
										<span class="stat-label">Tags</span>
										<span class="stat-value">{opp.shared_tags}</span>
									</div>
								</div>

								<div class="cluster-preview">{opp.preview}</div>

								{#if !bacteriaActive}
									<button class="btn-cluster" onclick={() => synthesizeOne(opp)}>
										Synthesize
									</button>
								{/if}

								{#if currentlyProcessing.includes(opp.matter_ids[0])}
									<div class="processing-overlay">Processing...</div>
								{/if}
							</div>
						{/each}
					</div>
				{/if}
			</div>
		</div>

		<!-- Results Panel -->
		<div class="panel">
			<div class="panel-header">
				<h2 class="panel-title">Syntheses</h2>
				<span class="panel-count mono">{synthesisResults.length}</span>
			</div>

			<div class="panel-content">
				{#if synthesisResults.length === 0}
					<div class="empty-state">
						<p>No syntheses yet</p>
						<p class="hint">Activate bacteria to begin</p>
					</div>
				{:else}
					<div class="list">
						{#each synthesisResults as result}
							<div class="result-card">
								<div class="result-header">
									<span class="result-id mono">{result.synthesis_id}</span>
									<span class={`type-badge ${getTypeColor(result.type)}`}>{result.type}</span>
								</div>
								<div class="result-label">{result.label}</div>
								<div class="result-from mono">← {result.matter_ids.join(', ')}</div>
							</div>
						{/each}
					</div>
				{/if}

				{#if errors.length > 0}
					<div class="errors">
						<h3 class="errors-title">Errors</h3>
						{#each errors as error}
							<div class="error-card">
								<div class="error-ids mono">{error.matter_ids.join(', ')}</div>
								<div class="error-message">{error.error}</div>
							</div>
						{/each}
					</div>
				{/if}
			</div>
		</div>
	</div>
</div>

<style>
	/* Layout */
	.bacteria-lab {
		max-width: 1600px;
		margin: 0 auto;
	}

	/* Header */
	.header {
		margin-bottom: var(--space-8);
	}

	.header-content {
		margin-bottom: var(--space-6);
	}

	.title {
		font-size: var(--text-3xl);
		font-weight: 500;
		color: var(--text-primary);
		margin: 0 0 var(--space-2) 0;
		letter-spacing: var(--tracking-tight);
	}

	.subtitle {
		font-size: var(--text-base);
		color: var(--text-secondary);
		margin: 0;
	}

	/* Status Bar */
	.status-bar {
		display: flex;
		align-items: center;
		justify-content: space-between;
		padding: var(--space-4);
		background: var(--surface-1);
		border: 1px solid var(--border-subtle);
		border-radius: var(--radius-lg);
		transition: all var(--duration-normal) var(--ease-water);
	}

	.status-bar.active {
		background: var(--surface-2);
		border-color: var(--glow-cyan);
		box-shadow: 0 0 20px rgba(92, 207, 230, 0.1);
	}

	.status-indicator {
		display: flex;
		align-items: center;
		gap: var(--space-3);
	}

	.status-dot {
		width: 8px;
		height: 8px;
		border-radius: 50%;
		background: var(--text-muted);
		transition: all var(--duration-normal);
	}

	.status-dot.pulsing {
		background: var(--glow-cyan);
		animation: pulse 2s infinite;
	}

	@keyframes pulse {
		0%,
		100% {
			opacity: 1;
			transform: scale(1);
		}
		50% {
			opacity: 0.6;
			transform: scale(1.2);
		}
	}

	.status-text {
		font-size: var(--text-sm);
		color: var(--text-secondary);
		font-family: var(--font-mono);
	}

	/* Controls */
	.controls {
		display: flex;
		gap: var(--space-3);
	}

	.btn-primary,
	.btn-secondary,
	.btn-warning,
	.btn-cluster {
		padding: var(--space-2) var(--space-4);
		border: 1px solid var(--border-visible);
		border-radius: var(--radius-md);
		font-size: var(--text-sm);
		font-weight: 500;
		font-family: var(--font-sans);
		cursor: pointer;
		transition: all var(--duration-fast) var(--ease-water);
	}

	.btn-primary {
		background: var(--glow-cyan);
		color: var(--void-0);
		border-color: var(--glow-cyan);
	}

	.btn-primary:hover:not(:disabled) {
		background: var(--glow-teal);
		border-color: var(--glow-teal);
		box-shadow: 0 0 16px rgba(92, 207, 230, 0.3);
	}

	.btn-primary:disabled {
		background: var(--surface-2);
		color: var(--text-muted);
		border-color: var(--border-subtle);
		cursor: not-allowed;
	}

	.btn-secondary {
		background: var(--surface-1);
		color: var(--text-secondary);
	}

	.btn-secondary:hover {
		background: var(--surface-2);
		color: var(--text-primary);
		border-color: var(--border-visible);
	}

	.btn-warning {
		background: var(--glow-amber);
		color: var(--void-0);
		border-color: var(--glow-amber);
	}

	.btn-warning:hover {
		background: var(--glow-coral);
		border-color: var(--glow-coral);
	}

	/* Grid */
	.grid {
		display: grid;
		grid-template-columns: 1fr 1fr;
		gap: var(--space-6);
	}

	@media (max-width: 1024px) {
		.grid {
			grid-template-columns: 1fr;
		}
	}

	/* Panel */
	.panel {
		background: var(--void-2);
		border: 1px solid var(--border-subtle);
		border-radius: var(--radius-lg);
		overflow: hidden;
		display: flex;
		flex-direction: column;
		height: 70vh;
	}

	.panel-header {
		display: flex;
		align-items: center;
		justify-content: space-between;
		padding: var(--space-4) var(--space-5);
		border-bottom: 1px solid var(--border-subtle);
	}

	.panel-title {
		font-size: var(--text-lg);
		font-weight: 500;
		color: var(--text-primary);
		margin: 0;
	}

	.panel-count {
		font-size: var(--text-sm);
		color: var(--text-muted);
	}

	.panel-content {
		flex: 1;
		overflow-y: auto;
		padding: var(--space-4);
	}

	/* List */
	.list {
		display: flex;
		flex-direction: column;
		gap: var(--space-3);
	}

	/* Cluster Card */
	.cluster-card {
		position: relative;
		background: var(--surface-1);
		border: 1px solid var(--border-subtle);
		border-radius: var(--radius-md);
		padding: var(--space-4);
		transition: all var(--duration-fast) var(--ease-water);
	}

	.cluster-card:hover {
		background: var(--surface-2);
		border-color: var(--border-visible);
	}

	.cluster-header {
		display: flex;
		align-items: center;
		justify-content: space-between;
		margin-bottom: var(--space-3);
	}

	.cluster-meta {
		display: flex;
		gap: var(--space-3);
	}

	.meta-item {
		font-size: var(--text-xs);
		color: var(--text-muted);
	}

	.type-badge {
		padding: var(--space-1) var(--space-3);
		border-radius: var(--radius-sm);
		font-size: var(--text-xs);
		font-weight: 500;
		text-transform: uppercase;
		letter-spacing: var(--tracking-wide);
	}

	.type-medicine {
		background: rgba(92, 207, 230, 0.15);
		color: var(--glow-cyan);
	}

	.type-material {
		background: rgba(157, 124, 216, 0.15);
		color: var(--glow-violet);
	}

	.type-fuel {
		background: rgba(230, 169, 89, 0.15);
		color: var(--glow-amber);
	}

	.type-toxin {
		background: rgba(232, 90, 90, 0.15);
		color: var(--glow-coral);
	}

	.type-unknown {
		background: var(--surface-2);
		color: var(--text-muted);
	}

	.cluster-ids {
		font-size: var(--text-xs);
		color: var(--text-muted);
		margin-bottom: var(--space-3);
	}

	.cluster-stats {
		display: flex;
		gap: var(--space-4);
		margin-bottom: var(--space-3);
	}

	.stat {
		display: flex;
		flex-direction: column;
		gap: var(--space-1);
	}

	.stat-label {
		font-size: var(--text-xs);
		color: var(--text-muted);
		text-transform: uppercase;
		letter-spacing: var(--tracking-wide);
	}

	.stat-value {
		font-size: var(--text-sm);
		color: var(--text-secondary);
		font-family: var(--font-mono);
	}

	.cluster-preview {
		font-size: var(--text-sm);
		color: var(--text-secondary);
		line-height: var(--leading-relaxed);
		margin-bottom: var(--space-3);
		opacity: 0.8;
	}

	.btn-cluster {
		width: 100%;
		background: var(--surface-2);
		color: var(--text-secondary);
	}

	.btn-cluster:hover {
		background: var(--surface-3);
		color: var(--glow-cyan);
		border-color: var(--glow-cyan);
	}

	.processing-overlay {
		position: absolute;
		inset: 0;
		background: rgba(8, 11, 16, 0.8);
		display: flex;
		align-items: center;
		justify-content: center;
		border-radius: var(--radius-md);
		font-size: var(--text-sm);
		color: var(--glow-cyan);
		font-family: var(--font-mono);
	}

	/* Result Card */
	.result-card {
		background: var(--surface-1);
		border: 1px solid var(--border-subtle);
		border-left: 3px solid var(--glow-cyan);
		border-radius: var(--radius-md);
		padding: var(--space-3);
		transition: all var(--duration-fast) var(--ease-water);
	}

	.result-card:hover {
		background: var(--surface-2);
	}

	.result-header {
		display: flex;
		align-items: center;
		justify-content: space-between;
		margin-bottom: var(--space-2);
	}

	.result-id {
		font-size: var(--text-sm);
		color: var(--text-secondary);
	}

	.result-label {
		font-size: var(--text-base);
		color: var(--text-primary);
		margin-bottom: var(--space-2);
	}

	.result-from {
		font-size: var(--text-xs);
		color: var(--text-muted);
	}

	/* Errors */
	.errors {
		margin-top: var(--space-6);
		padding-top: var(--space-4);
		border-top: 1px solid var(--border-subtle);
	}

	.errors-title {
		font-size: var(--text-sm);
		font-weight: 500;
		color: var(--glow-coral);
		margin: 0 0 var(--space-3) 0;
		text-transform: uppercase;
		letter-spacing: var(--tracking-wide);
	}

	.error-card {
		background: rgba(232, 90, 90, 0.1);
		border: 1px solid rgba(232, 90, 90, 0.3);
		border-radius: var(--radius-sm);
		padding: var(--space-3);
		margin-bottom: var(--space-2);
	}

	.error-ids {
		font-size: var(--text-xs);
		color: var(--text-muted);
		margin-bottom: var(--space-1);
	}

	.error-message {
		font-size: var(--text-sm);
		color: var(--glow-coral);
	}

	/* Empty State */
	.empty-state {
		text-align: center;
		padding: var(--space-12) var(--space-4);
		color: var(--text-muted);
	}

	.empty-state p {
		margin: var(--space-2) 0;
	}

	.hint {
		font-size: var(--text-sm);
		color: var(--text-ghost);
	}

	/* Utilities */
	.mono {
		font-family: var(--font-mono);
	}
</style>
