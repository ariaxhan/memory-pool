/**
 * WebLLM reactive state management using Svelte 5 runes
 * Handles LLM initialization, generation, and status tracking
 */

import type { LLMStatus, OracleMode, OracleContext, InitOptions } from './types';
import * as prompts from './prompts';
import { detectWebGPU, selectOptimalModel, type GPUCapabilities } from './capabilities';

// Internal state using Svelte 5 runes
let _status = $state<LLMStatus>('idle');
let _downloadProgress = $state(0);
let _modelId = $state<string | null>(null);
let _error = $state<string | null>(null);
let _webgpuSupported = $state<boolean | null>(null);
let _gpuCapabilities = $state<GPUCapabilities | null>(null);

// WebLLM engine instance (lazy loaded)
let engine: unknown = null;
let enginePromise: Promise<unknown> | null = null;

/**
 * Dynamically import WebLLM to avoid SSR issues
 */
async function getWebLLM() {
	if (typeof window === 'undefined') {
		throw new Error('WebLLM can only be used in the browser');
	}
	return await import('@mlc-ai/web-llm');
}

/**
 * Initialize the WebLLM engine
 */
async function initializeEngine(options: InitOptions = {}): Promise<void> {
	// Check WebGPU support first
	const capabilities = await detectWebGPU();
	_gpuCapabilities = capabilities;
	_webgpuSupported = capabilities.supported;

	if (!capabilities.supported) {
		_status = 'unsupported';
		_error = 'WebGPU is not supported in this browser';
		return;
	}

	// Prevent double initialization
	if (enginePromise && !options.forceReload) {
		await enginePromise;
		return;
	}

	_status = 'loading';
	_error = null;

	try {
		const webllm = await getWebLLM();

		// Select model
		const selectedModel = selectOptimalModel(capabilities);
		if (!selectedModel && !options.modelId) {
			_status = 'unsupported';
			_error = 'No suitable model available for this hardware';
			return;
		}
		const modelId = options.modelId || selectedModel?.id || 'SmolLM2-360M-Instruct-q4f16_1-MLC';
		_modelId = modelId;

		// Create engine with progress callback
		enginePromise = webllm.CreateMLCEngine(modelId, {
			initProgressCallback: (progress: { text: string; progress: number }) => {
				_status = 'downloading';
				_downloadProgress = Math.round(progress.progress * 100);
			}
		});

		engine = await enginePromise;
		_status = 'ready';
		_downloadProgress = 100;
	} catch (err) {
		_status = 'error';
		_error = err instanceof Error ? err.message : 'Failed to initialize LLM';
		engine = null;
		enginePromise = null;
	}
}

/**
 * Generate text using the LLM
 */
async function generate(prompt: string, maxTokens: number = 100): Promise<string> {
	if (!engine || _status !== 'ready') {
		throw new Error('LLM not ready');
	}

	const previousStatus = _status;
	_status = 'generating';

	try {
		const webllm = await getWebLLM();
		const response = await (engine as InstanceType<typeof webllm.MLCEngine>).chat.completions.create(
			{
				messages: [{ role: 'user', content: prompt }],
				max_tokens: maxTokens,
				temperature: 0.7
			}
		);

		_status = 'ready';
		return response.choices[0]?.message?.content || '';
	} catch (err) {
		_status = previousStatus;
		throw err;
	}
}

/**
 * Generate a memory name from raw text
 */
async function generateMemoryName(rawText: string): Promise<string> {
	if (_status !== 'ready') {
		return prompts.fallbacks.memoryName(rawText);
	}

	try {
		const prompt = prompts.memoryName(rawText);
		const result = await generate(prompt, 20);
		// Clean up the result - remove quotes, trim
		return result.replace(/^["']|["']$/g, '').trim() || prompts.fallbacks.memoryName(rawText);
	} catch {
		return prompts.fallbacks.memoryName(rawText);
	}
}

/**
 * Generate the pool's reaction to a memory
 */
async function generatePoolReaction(memory: {
	raw: string;
	toxicity: number;
	nutrient_density: number;
}): Promise<string> {
	if (_status !== 'ready') {
		return prompts.fallbacks.poolReaction(memory.toxicity, memory.nutrient_density);
	}

	try {
		const prompt = prompts.poolReaction(memory);
		const result = await generate(prompt, 60);
		return result.trim() || prompts.fallbacks.poolReaction(memory.toxicity, memory.nutrient_density);
	} catch {
		return prompts.fallbacks.poolReaction(memory.toxicity, memory.nutrient_density);
	}
}

/**
 * Generate a synthesis description
 */
async function generateSynthesisDescription(type: string, sourceCount: number): Promise<string> {
	if (_status !== 'ready') {
		return prompts.fallbacks.synthesisDescription(type, sourceCount);
	}

	try {
		const prompt = prompts.synthesisDescription(type, sourceCount);
		const result = await generate(prompt, 50);
		return result.trim() || prompts.fallbacks.synthesisDescription(type, sourceCount);
	} catch {
		return prompts.fallbacks.synthesisDescription(type, sourceCount);
	}
}

/**
 * Analyze for the Oracle based on mode and context
 */
async function analyzeForOracle(mode: OracleMode, context: OracleContext): Promise<string> {
	if (_status !== 'ready') {
		return prompts.fallbacks.oracleAnalysis(mode);
	}

	try {
		const prompt = prompts.oracleAnalysis(mode, context);
		const result = await generate(prompt, 100);
		return result.trim() || prompts.fallbacks.oracleAnalysis(mode);
	} catch {
		return prompts.fallbacks.oracleAnalysis(mode);
	}
}

/**
 * Classify toxicity level (0-5)
 */
async function classifyToxicity(rawText: string): Promise<number> {
	if (_status !== 'ready') {
		return prompts.fallbacks.classifyToxicity(rawText);
	}

	try {
		const prompt = prompts.classifyToxicity(rawText);
		const result = await generate(prompt, 5);
		const num = parseInt(result.trim(), 10);
		return isNaN(num) ? prompts.fallbacks.classifyToxicity(rawText) : Math.min(5, Math.max(0, num));
	} catch {
		return prompts.fallbacks.classifyToxicity(rawText);
	}
}

/**
 * Classify nutrient density (0-5)
 */
async function classifyNutrientDensity(rawText: string): Promise<number> {
	if (_status !== 'ready') {
		return prompts.fallbacks.classifyNutrientDensity(rawText);
	}

	try {
		const prompt = prompts.classifyNutrientDensity(rawText);
		const result = await generate(prompt, 5);
		const num = parseInt(result.trim(), 10);
		return isNaN(num) ? prompts.fallbacks.classifyNutrientDensity(rawText) : Math.min(5, Math.max(0, num));
	} catch {
		return prompts.fallbacks.classifyNutrientDensity(rawText);
	}
}

/**
 * Suggest tags for content
 */
async function suggestTags(rawText: string): Promise<string> {
	if (_status !== 'ready') {
		return prompts.fallbacks.suggestTags(rawText);
	}

	try {
		const prompt = prompts.suggestTags(rawText);
		const result = await generate(prompt, 30);
		return result.trim() || prompts.fallbacks.suggestTags(rawText);
	} catch {
		return prompts.fallbacks.suggestTags(rawText);
	}
}

/**
 * Suggest decay state
 */
async function suggestDecayState(rawText: string, ageHint?: string): Promise<string> {
	if (_status !== 'ready') {
		return prompts.fallbacks.suggestDecayState();
	}

	try {
		const prompt = prompts.suggestDecayState(rawText, ageHint);
		const result = await generate(prompt, 10);
		const state = result.trim().toLowerCase();
		const valid = ['fresh', 'stable', 'fading', 'composting', 'archived'];
		return valid.includes(state) ? state : prompts.fallbacks.suggestDecayState();
	} catch {
		return prompts.fallbacks.suggestDecayState();
	}
}

/**
 * Classify all attributes in one call (most efficient)
 */
async function classifyAll(rawText: string): Promise<{
	toxicity: number;
	nutrient_density: number;
	tags: string;
	decay_state: string;
	name: string;
}> {
	if (_status !== 'ready') {
		return prompts.fallbacks.classifyAll(rawText);
	}

	try {
		const prompt = prompts.classifyAll(rawText);
		const result = await generate(prompt, 150);

		// Try to parse JSON from result
		const jsonMatch = result.match(/\{[\s\S]*\}/);
		if (!jsonMatch) {
			return prompts.fallbacks.classifyAll(rawText);
		}

		const parsed = JSON.parse(jsonMatch[0]);
		return {
			toxicity: Math.min(5, Math.max(0, Number(parsed.toxicity) || 0)),
			nutrient_density: Math.min(5, Math.max(0, Number(parsed.nutrient_density) || 0)),
			tags: String(parsed.tags || ''),
			decay_state: parsed.decay_state || 'stable',
			name: String(parsed.name || prompts.fallbacks.memoryName(rawText))
		};
	} catch {
		return prompts.fallbacks.classifyAll(rawText);
	}
}

/**
 * Reset the LLM state
 */
function reset(): void {
	_status = 'idle';
	_downloadProgress = 0;
	_modelId = null;
	_error = null;
	engine = null;
	enginePromise = null;
}

/**
 * Exported LLM state object with reactive getters and methods
 */
export const llm = {
	// Status getters
	get status(): LLMStatus {
		return _status;
	},
	get downloadProgress(): number {
		return _downloadProgress;
	},
	get modelId(): string | null {
		return _modelId;
	},
	get error(): string | null {
		return _error;
	},
	get isReady(): boolean {
		return _status === 'ready';
	},
	get isGenerating(): boolean {
		return _status === 'generating';
	},
	get webgpuSupported(): boolean | null {
		return _webgpuSupported;
	},
	get gpuCapabilities(): GPUCapabilities | null {
		return _gpuCapabilities;
	},

	// Actions
	initialize: initializeEngine,
	generateMemoryName,
	generatePoolReaction,
	generateSynthesisDescription,
	analyzeForOracle,
	reset,

	// Classification actions
	classifyToxicity,
	classifyNutrientDensity,
	suggestTags,
	suggestDecayState,
	classifyAll
};
