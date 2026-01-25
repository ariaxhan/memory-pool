/**
 * WebLLM TypeScript interfaces
 *
 * Type definitions for browser-side LLM integration using @mlc-ai/web-llm.
 * All LLM inference runs client-side via WebGPU - no server required.
 */

import type { MemoryMatter } from '$lib/stores/matter';

// Oracle modes for analysis prompts
export type OracleMode = 'patterns' | 'connections' | 'decay' | 'synthesis' | 'temporal';

// -----------------------------------------------------------------------------
// LLM Status & State
// -----------------------------------------------------------------------------

/**
 * LLM engine status states
 */
export type LLMStatus =
	| 'idle' // Not initialized
	| 'loading' // Loading engine/model
	| 'downloading' // Downloading model weights
	| 'ready' // Ready for generation
	| 'generating' // Currently generating
	| 'error' // Error state
	| 'unsupported'; // WebGPU not available

/**
 * Core LLM state object
 */
export interface LLMState {
	status: LLMStatus;
	downloadProgress: number; // 0-100
	downloadStage: string; // Current download stage description
	modelId: string | null;
	error: string | null;
	webgpuSupported: boolean | null;
	lastGenerationTime: number | null; // ms
}

// -----------------------------------------------------------------------------
// Initialization Options
// -----------------------------------------------------------------------------

/**
 * Model tier identifiers
 */
export type ModelTier = 'minimal' | 'standard' | 'quality';

/**
 * Options for initializing the LLM engine
 */
export interface InitOptions {
	modelId?: string; // Override automatic model selection
	tier?: ModelTier; // Preferred quality tier
	forceReload?: boolean; // Reload even if already initialized
	onProgress?: (progress: InitProgress) => void; // Progress callback
}

/**
 * Initialization progress report
 */
export interface InitProgress {
	stage: string; // 'downloading' | 'loading' | 'initializing'
	progress: number; // 0-1
	text: string; // Human-readable status
	timeElapsed?: number; // ms since init started
	estimatedTimeRemaining?: number; // ms estimate
}

// -----------------------------------------------------------------------------
// Generation Options
// -----------------------------------------------------------------------------

/**
 * Options for text generation
 */
export interface GenerateOptions {
	maxTokens?: number; // Maximum tokens to generate (default: 100)
	temperature?: number; // Sampling temperature (default: 0.7)
	topP?: number; // Nucleus sampling (default: 0.9)
	stream?: boolean; // Enable streaming (default: false)
	stopSequences?: string[]; // Stop generation at these sequences
	signal?: AbortSignal; // Abort controller signal
}

/**
 * Generation result
 */
export interface GenerateResult {
	text: string;
	usage: {
		promptTokens: number;
		completionTokens: number;
		totalTokens: number;
	};
	finishReason: 'stop' | 'length' | 'abort';
	generationTime: number; // ms
}

// -----------------------------------------------------------------------------
// WebGPU Capabilities
// -----------------------------------------------------------------------------

/**
 * WebGPU detection result
 */
export interface WebGPUCapabilities {
	supported: boolean;
	vendor: string | null; // GPU vendor (e.g., 'apple', 'nvidia', 'amd', 'intel')
	architecture: string | null; // GPU architecture if available
	memoryMB: number | null; // Estimated VRAM in MB
	maxBufferSize: number | null; // Max buffer size in bytes
	features: string[]; // Supported WebGPU features
	limits: GPULimits | null;
	detectedAt: number; // Timestamp of detection
}

/**
 * GPU limits subset relevant for LLM inference
 */
export interface GPULimits {
	maxStorageBufferBindingSize: number;
	maxBufferSize: number;
	maxComputeWorkgroupStorageSize: number;
	maxComputeInvocationsPerWorkgroup: number;
}

// -----------------------------------------------------------------------------
// Worker Message Types
// -----------------------------------------------------------------------------

/**
 * Messages sent from main thread to worker
 */
export type WorkerMessageToWorker =
	| { type: 'init'; payload: InitWorkerPayload }
	| { type: 'generate'; payload: GenerateWorkerPayload }
	| { type: 'abort'; payload: AbortWorkerPayload }
	| { type: 'unload'; payload: null }
	| { type: 'ping'; payload: null };

/**
 * Messages sent from worker to main thread
 */
export type WorkerMessageFromWorker =
	| { type: 'status'; payload: LLMStatus }
	| { type: 'progress'; payload: InitProgress }
	| { type: 'result'; payload: GenerateResultPayload }
	| { type: 'stream'; payload: StreamChunkPayload }
	| { type: 'error'; payload: ErrorPayload }
	| { type: 'pong'; payload: { timestamp: number } };

// Worker message payloads
export interface InitWorkerPayload {
	modelId: string;
	options?: Omit<InitOptions, 'onProgress'>;
}

export interface GenerateWorkerPayload {
	id: string; // Unique request ID for tracking
	prompt: string;
	systemPrompt?: string;
	options?: GenerateOptions;
}

export interface AbortWorkerPayload {
	id: string;
}

export interface GenerateResultPayload {
	id: string;
	result: GenerateResult;
}

export interface StreamChunkPayload {
	id: string;
	chunk: string;
	done: boolean;
}

export interface ErrorPayload {
	message: string;
	code?: string;
	id?: string; // Associated request ID if applicable
}

// -----------------------------------------------------------------------------
// Prompt Types (for type-safe prompt building)
// -----------------------------------------------------------------------------

/**
 * Context for oracle analysis prompts
 */
export interface OracleContext {
	mode: OracleMode;
	targetId?: string; // Memory/synthesis ID being analyzed
	targetData?: Record<string, unknown>; // Additional context data
	previousAnalysis?: string; // For follow-up queries
	memories?: Array<{
		id: string;
		raw: string;
		tags: string;
		toxicity: number;
		nutrient_density: number;
		decay_state: string;
	}>;
	poolHealth?: number;
	matterCount?: number;
	recentActivity?: string;
	focusArea?: string;
}

/**
 * Memory naming context
 */
export interface MemoryNameContext {
	raw: string;
	source_type?: string;
	layers?: string;
	toxicity?: number;
	nutrient_density?: number;
}

/**
 * Pool reaction context
 */
export interface PoolReactionContext {
	memory: MemoryMatter;
	poolHealth?: number;
	recentReactions?: string[];
}

/**
 * Synthesis description context
 */
export interface SynthesisContext {
	type: string;
	derivedFrom: string[];
	memoryPreviews?: string[];
}

// -----------------------------------------------------------------------------
// Model Configuration
// -----------------------------------------------------------------------------

/**
 * Model configuration for a specific tier
 */
export interface ModelConfig {
	id: string;
	name: string;
	tier: ModelTier;
	parameters: string; // e.g., '360M', '1B'
	downloadSize: string; // e.g., '~400MB'
	vramRequired: string; // e.g., '~400MB'
	speedRating: 'fast' | 'medium' | 'slow';
	qualityRating: 'basic' | 'good' | 'excellent';
}

/**
 * Available model tiers mapping
 */
export interface ModelTiers {
	minimal: ModelConfig;
	standard: ModelConfig;
	quality: ModelConfig;
}

// -----------------------------------------------------------------------------
// Cache Types
// -----------------------------------------------------------------------------

/**
 * Cached generation result
 */
export interface CachedGeneration {
	key: string; // Hash of prompt + options
	result: GenerateResult;
	cachedAt: number;
	expiresAt: number;
}

/**
 * Cache statistics
 */
export interface CacheStats {
	hits: number;
	misses: number;
	size: number;
	maxSize: number;
}

// -----------------------------------------------------------------------------
// Legacy compatibility types (for existing worker.ts usage)
// -----------------------------------------------------------------------------

export type WorkerMessageType =
	| 'init'
	| 'generate'
	| 'abort'
	| 'status'
	| 'progress'
	| 'result'
	| 'error';

export interface WorkerMessage {
	type: WorkerMessageType;
	payload: unknown;
}

export interface DownloadProgress {
	stage: string;
	progress: number;
	text?: string;
}

export interface InitMessage {
	type: 'init';
	payload: { modelId: string };
}

export interface GenerateMessage {
	type: 'generate';
	payload: { prompt: string; maxTokens: number; id: string };
}

export interface AbortMessage {
	type: 'abort';
	payload: { id: string };
}

export interface StatusMessage {
	type: 'status';
	payload: LLMStatus;
}

export interface ProgressMessage {
	type: 'progress';
	payload: DownloadProgress;
}

export interface ResultMessage {
	type: 'result';
	payload: { id: string; text: string };
}

export interface ErrorMessage {
	type: 'error';
	payload: { message: string; id?: string };
}

// Alias for backward compatibility
export type GenerationOptions = GenerateOptions;
