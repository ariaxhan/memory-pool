/**
 * LLM Engine wrapper for WebLLM
 *
 * Manages the Web Worker lifecycle and provides a Promise-based API
 * for LLM generation with timeout handling and retry logic.
 */
import { browser } from '$app/environment';
import type {
  WorkerIncomingMessage,
  WorkerOutgoingMessage,
  StatusResponse,
  ProgressResponse,
  ResultResponse,
  StreamResponse,
  ErrorResponse
} from './worker';

// Types
export type LLMStatus = 'idle' | 'loading' | 'downloading' | 'ready' | 'generating' | 'error' | 'unsupported';

export interface InitOptions {
  modelId?: string;
  onProgress?: (progress: ProgressInfo) => void;
}

export interface ProgressInfo {
  stage: string;
  progress: number;
  text?: string;
}

export interface GenerateOptions {
  prompt: string;
  systemPrompt?: string;
  maxTokens?: number;
  temperature?: number;
  stream?: boolean;
  onToken?: (token: string) => void;
  timeout?: number;
}

export interface GenerateResult {
  text: string;
  usage?: {
    promptTokens: number;
    completionTokens: number;
    totalTokens: number;
  };
}

// Constants
const DEFAULT_MODEL_ID = 'SmolLM2-360M-Instruct-q4f16_1-MLC';
const DEFAULT_TIMEOUT = 60000; // 60 seconds
const MAX_RETRIES = 2;

/**
 * LLM Engine class that manages the Web Worker
 */
export class LLMEngine {
  private worker: Worker | null = null;
  private status: LLMStatus = 'idle';
  private modelId: string | null = null;
  private error: string | null = null;

  private pendingRequests: Map<
    string,
    {
      resolve: (result: GenerateResult) => void;
      reject: (error: Error) => void;
      onToken?: (token: string) => void;
      timeout: ReturnType<typeof setTimeout>;
    }
  > = new Map();

  private progressCallback: ((progress: ProgressInfo) => void) | null = null;
  private statusCallbacks: Set<(status: LLMStatus) => void> = new Set();

  constructor() {
    // Only initialize in browser
    if (!browser) {
      this.status = 'unsupported';
    }
  }

  /**
   * Get current status
   */
  getStatus(): LLMStatus {
    return this.status;
  }

  /**
   * Get current model ID
   */
  getModelId(): string | null {
    return this.modelId;
  }

  /**
   * Get last error message
   */
  getError(): string | null {
    return this.error;
  }

  /**
   * Check if engine is ready
   */
  isReady(): boolean {
    return this.status === 'ready';
  }

  /**
   * Check if currently generating
   */
  isGenerating(): boolean {
    return this.status === 'generating';
  }

  /**
   * Subscribe to status changes
   */
  onStatusChange(callback: (status: LLMStatus) => void): () => void {
    this.statusCallbacks.add(callback);
    return () => this.statusCallbacks.delete(callback);
  }

  /**
   * Update status and notify listeners
   */
  private setStatus(status: LLMStatus): void {
    this.status = status;
    this.statusCallbacks.forEach((cb) => cb(status));
  }

  /**
   * Create and initialize the Web Worker
   */
  private createWorker(): Worker {
    if (this.worker) {
      return this.worker;
    }

    this.worker = new Worker(new URL('./worker.ts', import.meta.url), {
      type: 'module'
    });

    this.worker.onmessage = (event: MessageEvent<WorkerOutgoingMessage>) => {
      this.handleWorkerMessage(event.data);
    };

    this.worker.onerror = (event) => {
      this.error = event.message || 'Worker error';
      this.setStatus('error');
    };

    return this.worker;
  }

  /**
   * Handle messages from the worker
   */
  private handleWorkerMessage(message: WorkerOutgoingMessage): void {
    switch (message.type) {
      case 'status':
        this.handleStatusMessage(message as StatusResponse);
        break;

      case 'progress':
        this.handleProgressMessage(message as ProgressResponse);
        break;

      case 'result':
        this.handleResultMessage(message as ResultResponse);
        break;

      case 'stream':
        this.handleStreamMessage(message as StreamResponse);
        break;

      case 'error':
        this.handleErrorMessage(message as ErrorResponse);
        break;
    }
  }

  private handleStatusMessage(message: StatusResponse): void {
    const { status, modelId } = message.payload;
    this.setStatus(status);
    if (modelId) {
      this.modelId = modelId;
    }
  }

  private handleProgressMessage(message: ProgressResponse): void {
    const { stage, progress, text } = message.payload;

    if (stage === 'downloading') {
      this.setStatus('downloading');
    } else if (stage === 'initializing') {
      this.setStatus('loading');
    }

    if (this.progressCallback) {
      this.progressCallback({ stage, progress, text });
    }
  }

  private handleResultMessage(message: ResultResponse): void {
    const { id, text, usage } = message.payload;
    const pending = this.pendingRequests.get(id);

    if (pending) {
      clearTimeout(pending.timeout);
      this.pendingRequests.delete(id);
      pending.resolve({ text, usage });
    }
  }

  private handleStreamMessage(message: StreamResponse): void {
    const { id, token } = message.payload;
    const pending = this.pendingRequests.get(id);

    if (pending && pending.onToken && token) {
      pending.onToken(token);
    }
  }

  private handleErrorMessage(message: ErrorResponse): void {
    const { message: errorMessage, id } = message.payload;
    this.error = errorMessage;

    if (id) {
      const pending = this.pendingRequests.get(id);
      if (pending) {
        clearTimeout(pending.timeout);
        this.pendingRequests.delete(id);
        pending.reject(new Error(errorMessage));
      }
    }
  }

  /**
   * Send message to worker
   */
  private postMessage(message: WorkerIncomingMessage): void {
    if (!this.worker) {
      throw new Error('Worker not initialized');
    }
    this.worker.postMessage(message);
  }

  /**
   * Generate unique request ID
   */
  private generateId(): string {
    return `${Date.now()}-${Math.random().toString(36).slice(2, 11)}`;
  }

  /**
   * Initialize the engine with a model
   */
  async initialize(options: InitOptions = {}): Promise<void> {
    if (!browser) {
      throw new Error('LLM Engine requires browser environment');
    }

    const { modelId = DEFAULT_MODEL_ID, onProgress } = options;

    this.progressCallback = onProgress || null;
    this.error = null;

    try {
      this.createWorker();
      this.setStatus('loading');

      await new Promise<void>((resolve, reject) => {
        const statusHandler = (status: LLMStatus) => {
          if (status === 'ready') {
            this.statusCallbacks.delete(statusHandler);
            resolve();
          } else if (status === 'error') {
            this.statusCallbacks.delete(statusHandler);
            reject(new Error(this.error || 'Initialization failed'));
          }
        };

        this.statusCallbacks.add(statusHandler);

        this.postMessage({
          type: 'init',
          payload: { modelId }
        });
      });
    } catch (error) {
      this.setStatus('error');
      throw error;
    }
  }

  /**
   * Generate text with retry logic
   */
  async generate(options: GenerateOptions): Promise<GenerateResult> {
    const { timeout = DEFAULT_TIMEOUT, ...generateOptions } = options;

    let lastError: Error | null = null;

    for (let attempt = 0; attempt <= MAX_RETRIES; attempt++) {
      try {
        return await this.generateOnce(generateOptions, timeout);
      } catch (error) {
        lastError = error instanceof Error ? error : new Error(String(error));

        // Don't retry on abort or certain errors
        if (
          lastError.message.includes('aborted') ||
          lastError.message.includes('not initialized') ||
          lastError.message.includes('unsupported')
        ) {
          throw lastError;
        }

        // Wait before retry (exponential backoff)
        if (attempt < MAX_RETRIES) {
          await new Promise((resolve) => setTimeout(resolve, 1000 * (attempt + 1)));
        }
      }
    }

    throw lastError || new Error('Generation failed after retries');
  }

  /**
   * Single generation attempt
   */
  private async generateOnce(
    options: Omit<GenerateOptions, 'timeout'>,
    timeout: number
  ): Promise<GenerateResult> {
    if (!browser) {
      throw new Error('LLM Engine requires browser environment');
    }

    if (this.status === 'unsupported') {
      throw new Error('WebGPU is not supported in this browser');
    }

    if (!this.isReady()) {
      throw new Error('Engine not initialized. Call initialize() first.');
    }

    const id = this.generateId();
    const { prompt, systemPrompt, maxTokens, temperature, stream, onToken } = options;

    return new Promise((resolve, reject) => {
      // Set up timeout
      const timeoutId = setTimeout(() => {
        this.pendingRequests.delete(id);
        this.abort(id);
        reject(new Error(`Generation timed out after ${timeout}ms`));
      }, timeout);

      // Store pending request
      this.pendingRequests.set(id, {
        resolve,
        reject,
        onToken,
        timeout: timeoutId
      });

      // Send generate message
      this.postMessage({
        type: 'generate',
        payload: {
          id,
          prompt,
          systemPrompt,
          maxTokens,
          temperature,
          stream
        }
      });
    });
  }

  /**
   * Abort a pending generation
   */
  abort(id?: string): void {
    if (!this.worker) return;

    if (id) {
      // Abort specific request
      const pending = this.pendingRequests.get(id);
      if (pending) {
        clearTimeout(pending.timeout);
        this.pendingRequests.delete(id);
        pending.reject(new Error('Generation aborted'));
      }

      this.postMessage({
        type: 'abort',
        payload: { id }
      });
    } else {
      // Abort all pending requests
      for (const [requestId, pending] of this.pendingRequests) {
        clearTimeout(pending.timeout);
        pending.reject(new Error('Generation aborted'));

        this.postMessage({
          type: 'abort',
          payload: { id: requestId }
        });
      }
      this.pendingRequests.clear();
    }
  }

  /**
   * Reset the engine
   */
  reset(): void {
    // Abort all pending requests
    this.abort();

    // Terminate worker
    if (this.worker) {
      this.worker.terminate();
      this.worker = null;
    }

    // Reset state
    this.status = browser ? 'idle' : 'unsupported';
    this.modelId = null;
    this.error = null;
    this.progressCallback = null;
    this.statusCallbacks.clear();
    this.pendingRequests.clear();
  }
}

// Singleton instance for convenience
let engineInstance: LLMEngine | null = null;

/**
 * Get the singleton LLM engine instance
 */
export function getLLMEngine(): LLMEngine {
  if (!engineInstance) {
    engineInstance = new LLMEngine();
  }
  return engineInstance;
}

/**
 * Reset the singleton instance
 */
export function resetLLMEngine(): void {
  if (engineInstance) {
    engineInstance.reset();
    engineInstance = null;
  }
}
