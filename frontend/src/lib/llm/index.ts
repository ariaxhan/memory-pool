/**
 * WebLLM public API exports
 *
 * Primary interface for browser-side LLM capabilities.
 * Uses WebGPU for in-browser inference with model caching.
 */

// Primary state object (Svelte 5 runes-based)
export { llm } from './state.svelte';

// Types
export type {
	LLMStatus,
	OracleMode,
	OracleContext,
	InitOptions,
	GenerationOptions,
	DownloadProgress,
	WorkerMessage,
	WorkerMessageType
} from './types';

// Capabilities detection
export {
	detectWebGPU,
	selectOptimalModel,
	checkBrowserSupport,
	AVAILABLE_MODELS
} from './capabilities';
export type { GPUCapabilities, ModelTier, ModelInfo } from './capabilities';

// Fallback prompts for use when LLM is unavailable
export { fallbacks as promptFallbacks } from './prompts';

// Engine class for advanced usage (worker-based)
export { LLMEngine, getLLMEngine, resetLLMEngine } from './engine';
export type { ProgressInfo, GenerateOptions, GenerateResult } from './engine';

// ═══════════════════════════════════════════════════════════════════════════
// Helper Functions
// ═══════════════════════════════════════════════════════════════════════════

import type { LLMStatus } from './types';

/**
 * Format bytes to human-readable string
 */
export function formatBytes(bytes: number): string {
	if (bytes === 0) return '0 B';
	const k = 1024;
	const sizes = ['B', 'KB', 'MB', 'GB'];
	const i = Math.floor(Math.log(bytes) / Math.log(k));
	return `${(bytes / Math.pow(k, i)).toFixed(1)} ${sizes[i]}`;
}

/**
 * Get status display text
 */
export function getStatusText(status: LLMStatus): string {
	switch (status) {
		case 'idle':
			return 'LLM Idle';
		case 'unsupported':
			return 'Not Supported';
		case 'downloading':
			return 'Downloading';
		case 'loading':
			return 'Loading';
		case 'ready':
			return 'LLM Ready';
		case 'generating':
			return 'Generating';
		case 'error':
			return 'Error';
		default:
			return 'Unknown';
	}
}

/**
 * Get status color (design token name)
 */
export function getStatusColor(status: LLMStatus): string {
	switch (status) {
		case 'ready':
			return 'var(--glow-teal)';
		case 'downloading':
		case 'loading':
			return 'var(--glow-cyan)';
		case 'generating':
			return 'var(--glow-violet)';
		case 'unsupported':
		case 'error':
			return 'var(--glow-coral)';
		case 'idle':
		default:
			return 'var(--text-muted)';
	}
}
