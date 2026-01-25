/**
 * WebGPU Detection & Model Selection
 *
 * Detects WebGPU capabilities and selects optimal model based on hardware.
 * Handles SSR by checking for browser environment.
 */

import type {
	WebGPUCapabilities,
	GPULimits,
	ModelConfig,
	ModelTier,
	ModelTiers
} from './types';

// -----------------------------------------------------------------------------
// Model Tiers
// -----------------------------------------------------------------------------

/**
 * Available model tiers with configurations
 * Ordered by resource requirements: minimal < standard < quality
 */
export const MODEL_TIERS: ModelTiers = {
	minimal: {
		id: 'SmolLM2-360M-Instruct-q4f16_1-MLC',
		name: 'SmolLM2 360M',
		tier: 'minimal',
		parameters: '360M',
		downloadSize: '~400MB',
		vramRequired: '~400MB',
		speedRating: 'fast',
		qualityRating: 'basic'
	},
	standard: {
		id: 'Phi-3.5-mini-instruct-q4f16_1-MLC',
		name: 'Phi 3.5 Mini',
		tier: 'standard',
		parameters: '3.8B',
		downloadSize: '~2GB',
		vramRequired: '~2.5GB',
		speedRating: 'medium',
		qualityRating: 'good'
	},
	quality: {
		id: 'Llama-3.2-1B-Instruct-q4f32_1-MLC',
		name: 'Llama 3.2 1B',
		tier: 'quality',
		parameters: '1B',
		downloadSize: '~1GB',
		vramRequired: '~1GB',
		speedRating: 'medium',
		qualityRating: 'excellent'
	}
};

/**
 * All available models as array for iteration
 */
export const ALL_MODELS: ModelConfig[] = [
	MODEL_TIERS.minimal,
	MODEL_TIERS.standard,
	MODEL_TIERS.quality
];

/**
 * Legacy compatibility: AVAILABLE_MODELS array with old interface
 */
export interface ModelInfo {
	id: string;
	tier: ModelTier;
	sizeApprox: string;
	description: string;
}

export const AVAILABLE_MODELS: ModelInfo[] = [
	{
		id: 'SmolLM2-360M-Instruct-q4f16_1-MLC',
		tier: 'minimal',
		sizeApprox: '~400MB',
		description: 'Fast, good for short generations'
	},
	{
		id: 'Phi-3.5-mini-instruct-q4f16_1-MLC',
		tier: 'standard',
		sizeApprox: '~2GB',
		description: 'Balanced quality and speed'
	},
	{
		id: 'Llama-3.2-1B-Instruct-q4f16_1-MLC',
		tier: 'quality',
		sizeApprox: '~1GB',
		description: 'Higher quality outputs'
	}
];

// -----------------------------------------------------------------------------
// Constants
// -----------------------------------------------------------------------------

const STORAGE_KEY = 'webgpu-capabilities';
const CACHE_DURATION_MS = 24 * 60 * 60 * 1000; // 24 hours

// VRAM thresholds for model selection (in MB)
const VRAM_THRESHOLDS = {
	minimal: 500, // 500MB minimum for SmolLM
	standard: 3000, // 3GB for Phi-3.5
	quality: 1500 // 1.5GB for Llama 1B
};

// -----------------------------------------------------------------------------
// WebGPU Detection
// -----------------------------------------------------------------------------

/**
 * Legacy interface for backward compatibility
 * Now an alias for WebGPUCapabilities
 */
export type GPUCapabilities = WebGPUCapabilities;

/**
 * Detect WebGPU capabilities
 *
 * Checks for WebGPU support and gathers GPU information.
 * Results are cached in localStorage for 24 hours.
 *
 * @returns WebGPU capabilities object
 */
export async function detectWebGPU(): Promise<WebGPUCapabilities> {
	// SSR guard
	if (typeof navigator === 'undefined' || typeof window === 'undefined') {
		return createUnsupportedCapabilities('SSR environment');
	}

	// Check cache first
	const cached = getCachedCapabilities();
	if (cached) {
		return cached;
	}

	// Check basic WebGPU support
	if (!('gpu' in navigator)) {
		const result = createUnsupportedCapabilities('WebGPU not available');
		cacheCapabilities(result);
		return result;
	}

	try {
		const gpu = navigator.gpu;
		const adapter = await gpu.requestAdapter();

		if (!adapter) {
			const result = createUnsupportedCapabilities('No GPU adapter available');
			cacheCapabilities(result);
			return result;
		}

		// Get adapter info - handle different browser implementations
		let adapterInfo: { vendor: string; architecture: string; device?: string; description?: string };
		if ('info' in adapter) {
			// Chrome/Edge style (newer API)
			const info = (adapter as GPUAdapter & { info: GPUAdapterInfo }).info;
			adapterInfo = {
				vendor: info.vendor,
				architecture: info.architecture,
				device: info.device,
				description: info.description
			};
		} else {
			// Fallback for older implementations or missing info
			adapterInfo = { vendor: 'unknown', architecture: '' };
		}

		// Request device to get limits
		const device = await adapter.requestDevice();
		const limits = extractLimits(device.limits);

		// Estimate memory based on limits
		const memoryMB = estimateMemory(limits, adapterInfo);

		// Get supported features
		const features = Array.from(adapter.features);

		const capabilities: WebGPUCapabilities = {
			supported: true,
			vendor: normalizeVendor(adapterInfo.vendor),
			architecture: adapterInfo.architecture || null,
			memoryMB,
			maxBufferSize: limits.maxBufferSize,
			features,
			limits,
			detectedAt: Date.now()
		};

		// Clean up device
		device.destroy();

		// Cache result
		cacheCapabilities(capabilities);

		return capabilities;
	} catch (error) {
		const message = error instanceof Error ? error.message : 'Unknown WebGPU error';
		const result = createUnsupportedCapabilities(message);
		cacheCapabilities(result);
		return result;
	}
}

/**
 * Create capabilities object for unsupported state
 */
function createUnsupportedCapabilities(_reason: string): WebGPUCapabilities {
	return {
		supported: false,
		vendor: null,
		architecture: null,
		memoryMB: null,
		maxBufferSize: null,
		features: [],
		limits: null,
		detectedAt: Date.now()
	};
}

/**
 * Extract relevant limits from GPUSupportedLimits
 */
function extractLimits(limits: GPUSupportedLimits): GPULimits {
	return {
		maxStorageBufferBindingSize: limits.maxStorageBufferBindingSize,
		maxBufferSize: limits.maxBufferSize,
		maxComputeWorkgroupStorageSize: limits.maxComputeWorkgroupStorageSize,
		maxComputeInvocationsPerWorkgroup: limits.maxComputeInvocationsPerWorkgroup
	};
}

/**
 * Normalize GPU vendor string
 */
function normalizeVendor(vendor: string): string {
	const v = vendor.toLowerCase();
	if (v.includes('apple')) return 'apple';
	if (v.includes('nvidia')) return 'nvidia';
	if (v.includes('amd') || v.includes('radeon')) return 'amd';
	if (v.includes('intel')) return 'intel';
	if (v.includes('qualcomm')) return 'qualcomm';
	return vendor || 'unknown';
}

/**
 * Estimate GPU memory based on limits and adapter info
 *
 * WebGPU doesn't expose VRAM directly, so we estimate based on:
 * - maxBufferSize (often correlates with available memory)
 * - Known vendor defaults
 */
function estimateMemory(
	limits: GPULimits,
	adapterInfo: { vendor: string; architecture: string }
): number | null {
	// Use maxBufferSize as a rough proxy (often 1/4 to 1/2 of VRAM)
	if (limits.maxBufferSize > 0) {
		const estimatedMB = Math.round((limits.maxBufferSize / (1024 * 1024)) * 2);
		return Math.min(estimatedMB, 16384); // Cap at 16GB
	}

	// Vendor-based defaults
	const vendor = normalizeVendor(adapterInfo.vendor);
	switch (vendor) {
		case 'apple':
			return 8192; // Assume unified memory Mac
		case 'nvidia':
			return 4096; // Conservative discrete GPU estimate
		case 'amd':
			return 4096;
		case 'intel':
			return 2048; // Integrated graphics
		default:
			return 2048;
	}
}

// -----------------------------------------------------------------------------
// Caching
// -----------------------------------------------------------------------------

/**
 * Get cached capabilities from localStorage
 */
function getCachedCapabilities(): WebGPUCapabilities | null {
	if (typeof localStorage === 'undefined') return null;

	try {
		const cached = localStorage.getItem(STORAGE_KEY);
		if (!cached) return null;

		const parsed = JSON.parse(cached) as WebGPUCapabilities;

		// Check if cache is still valid
		if (Date.now() - parsed.detectedAt > CACHE_DURATION_MS) {
			localStorage.removeItem(STORAGE_KEY);
			return null;
		}

		return parsed;
	} catch {
		return null;
	}
}

/**
 * Cache capabilities in localStorage
 */
function cacheCapabilities(capabilities: WebGPUCapabilities): void {
	if (typeof localStorage === 'undefined') return;

	try {
		localStorage.setItem(STORAGE_KEY, JSON.stringify(capabilities));
	} catch {
		// Ignore storage errors
	}
}

/**
 * Clear cached capabilities
 */
export function clearCapabilitiesCache(): void {
	if (typeof localStorage === 'undefined') return;
	localStorage.removeItem(STORAGE_KEY);
}

// -----------------------------------------------------------------------------
// Model Selection
// -----------------------------------------------------------------------------

/**
 * Select optimal model based on GPU capabilities
 *
 * Selection logic:
 * 1. If WebGPU unsupported, return null
 * 2. If specific tier requested, validate against capabilities
 * 3. Otherwise, select best tier that fits available VRAM
 *
 * @param capabilities - WebGPU detection result
 * @param preferredTier - Optional preferred tier
 * @returns Selected model config or null if unsupported
 */
export function selectOptimalModel(
	capabilities: WebGPUCapabilities | GPUCapabilities,
	preferredTier?: ModelTier
): ModelConfig | null {
	// No WebGPU support
	if (!capabilities.supported) {
		return null;
	}

	// Handle both old and new capabilities interface
	const memoryMB = 'memoryMB' in capabilities && capabilities.memoryMB
		? capabilities.memoryMB
		: 2048; // Default conservative estimate

	// If preferred tier specified, validate it
	if (preferredTier) {
		const model = MODEL_TIERS[preferredTier];
		const threshold = VRAM_THRESHOLDS[preferredTier];

		// Check if we have enough VRAM
		if (memoryMB >= threshold) {
			return model;
		}

		// Fall through to automatic selection
	}

	// Automatic selection based on available memory
	// Try from highest quality to lowest

	// Quality tier (Llama 1B) - needs ~1.5GB
	if (memoryMB >= VRAM_THRESHOLDS.quality) {
		return MODEL_TIERS.quality;
	}

	// Standard tier (Phi-3.5) - needs ~3GB
	// Note: Quality is actually smaller than standard for our selection
	if (memoryMB >= VRAM_THRESHOLDS.standard) {
		return MODEL_TIERS.standard;
	}

	// Minimal tier (SmolLM 360M) - needs ~500MB
	if (memoryMB >= VRAM_THRESHOLDS.minimal) {
		return MODEL_TIERS.minimal;
	}

	// Even minimal might not fit - return it anyway and let runtime fail gracefully
	return MODEL_TIERS.minimal;
}

/**
 * Check if a specific model can run on the detected hardware
 */
export function canRunModel(capabilities: WebGPUCapabilities, modelId: string): boolean {
	if (!capabilities.supported) return false;

	const memoryMB = capabilities.memoryMB ?? 2048;

	// Find the model config
	const model = ALL_MODELS.find((m) => m.id === modelId);
	if (!model) return false;

	// Check VRAM threshold
	const threshold = VRAM_THRESHOLDS[model.tier];
	return memoryMB >= threshold;
}

/**
 * Get recommended model for the current system
 *
 * Convenience function that detects and selects in one call.
 */
export async function getRecommendedModel(preferredTier?: ModelTier): Promise<{
	model: ModelConfig | null;
	capabilities: WebGPUCapabilities;
	reason: string;
}> {
	const capabilities = await detectWebGPU();

	if (!capabilities.supported) {
		return {
			model: null,
			capabilities,
			reason: 'WebGPU is not supported in this browser'
		};
	}

	const model = selectOptimalModel(capabilities, preferredTier);

	if (!model) {
		return {
			model: null,
			capabilities,
			reason: 'Insufficient GPU memory for LLM inference'
		};
	}

	const reason = preferredTier
		? `Selected ${model.name} (${preferredTier} tier as requested)`
		: `Selected ${model.name} based on ${capabilities.memoryMB}MB estimated VRAM`;

	return { model, capabilities, reason };
}

// -----------------------------------------------------------------------------
// Browser Support Check
// -----------------------------------------------------------------------------

/**
 * Quick check if browser likely supports WebLLM
 *
 * Does not perform full WebGPU detection - just checks basic requirements.
 * Useful for showing/hiding LLM features before full initialization.
 */
export function browserSupportsWebLLM(): boolean {
	// SSR guard
	if (typeof navigator === 'undefined') return false;

	// Check for WebGPU API
	if (!('gpu' in navigator)) return false;

	// Check for Web Workers
	if (typeof Worker === 'undefined') return false;

	// Check for IndexedDB (needed for model caching)
	if (typeof indexedDB === 'undefined') return false;

	return true;
}

/**
 * Check if the browser environment supports required features
 * Legacy interface for backward compatibility
 */
export function checkBrowserSupport(): {
	webgpu: boolean;
	workers: boolean;
	indexeddb: boolean;
	wasm: boolean;
} {
	const hasWindow = typeof window !== 'undefined';
	const hasNavigator = typeof navigator !== 'undefined';

	return {
		webgpu: hasNavigator && 'gpu' in navigator,
		workers: hasWindow && 'Worker' in window,
		indexeddb: hasWindow && 'indexedDB' in window,
		wasm: typeof WebAssembly !== 'undefined'
	};
}

/**
 * Get human-readable browser support status
 */
export function getBrowserSupportStatus(): {
	supported: boolean;
	missing: string[];
	recommendations: string[];
} {
	const missing: string[] = [];
	const recommendations: string[] = [];

	if (typeof navigator === 'undefined') {
		return {
			supported: false,
			missing: ['Browser environment required'],
			recommendations: ['Run in a browser, not server-side']
		};
	}

	if (!('gpu' in navigator)) {
		missing.push('WebGPU API');
		recommendations.push('Use Chrome 113+, Edge 113+, or Firefox Nightly');
	}

	if (typeof Worker === 'undefined') {
		missing.push('Web Workers');
	}

	if (typeof indexedDB === 'undefined') {
		missing.push('IndexedDB');
		recommendations.push('Enable cookies and storage in browser settings');
	}

	return {
		supported: missing.length === 0,
		missing,
		recommendations
	};
}

// Re-export ModelTier type for convenience
export type { ModelTier };
