/**
 * Web Worker for WebLLM inference
 *
 * Runs LLM operations off the main thread to keep UI responsive.
 * Handles model initialization, generation, and abort requests.
 */
import { MLCEngine, type InitProgressReport, type ChatCompletionMessageParam } from '@mlc-ai/web-llm';

// Types for worker communication
export type WorkerMessageType = 'init' | 'generate' | 'abort';

export interface InitMessage {
  type: 'init';
  payload: {
    modelId: string;
  };
}

export interface GenerateMessage {
  type: 'generate';
  payload: {
    id: string;
    prompt: string;
    systemPrompt?: string;
    maxTokens?: number;
    temperature?: number;
    stream?: boolean;
  };
}

export interface AbortMessage {
  type: 'abort';
  payload: {
    id: string;
  };
}

export type WorkerIncomingMessage = InitMessage | GenerateMessage | AbortMessage;

// Response types from worker to main thread
export type WorkerResponseType = 'status' | 'progress' | 'result' | 'stream' | 'error';

export interface StatusResponse {
  type: 'status';
  payload: {
    status: 'idle' | 'loading' | 'downloading' | 'ready' | 'generating' | 'error';
    modelId?: string;
  };
}

export interface ProgressResponse {
  type: 'progress';
  payload: {
    stage: string;
    progress: number;
    text?: string;
  };
}

export interface ResultResponse {
  type: 'result';
  payload: {
    id: string;
    text: string;
    usage?: {
      promptTokens: number;
      completionTokens: number;
      totalTokens: number;
    };
  };
}

export interface StreamResponse {
  type: 'stream';
  payload: {
    id: string;
    token: string;
    done: boolean;
  };
}

export interface ErrorResponse {
  type: 'error';
  payload: {
    message: string;
    id?: string;
  };
}

export type WorkerOutgoingMessage =
  | StatusResponse
  | ProgressResponse
  | ResultResponse
  | StreamResponse
  | ErrorResponse;

// Engine instance
let engine: MLCEngine | null = null;
let currentModelId: string | null = null;

// Track active generation for abort
let activeGenerationId: string | null = null;

/**
 * Send message to main thread
 */
function send(message: WorkerOutgoingMessage): void {
  self.postMessage(message);
}

/**
 * Update status
 */
function setStatus(status: StatusResponse['payload']['status'], modelId?: string): void {
  send({ type: 'status', payload: { status, modelId } });
}

/**
 * Handle initialization request
 */
async function handleInit(modelId: string): Promise<void> {
  try {
    // If already loaded with same model, skip
    if (engine && currentModelId === modelId) {
      setStatus('ready', modelId);
      return;
    }

    // Unload previous model if different
    if (engine && currentModelId !== modelId) {
      await engine.unload();
      engine = null;
      currentModelId = null;
    }

    setStatus('downloading');

    // Create engine with progress callback
    engine = new MLCEngine({
      initProgressCallback: (report: InitProgressReport) => {
        send({
          type: 'progress',
          payload: {
            stage: report.progress < 1 ? 'downloading' : 'initializing',
            progress: report.progress,
            text: report.text
          }
        });
      }
    });

    // Load the model
    await engine.reload(modelId);
    currentModelId = modelId;
    setStatus('ready', modelId);
  } catch (error) {
    const message = error instanceof Error ? error.message : 'Failed to initialize model';
    send({ type: 'error', payload: { message } });
    setStatus('error');
  }
}

/**
 * Handle generation request
 */
async function handleGenerate(
  id: string,
  prompt: string,
  systemPrompt?: string,
  maxTokens: number = 150,
  temperature: number = 0.7,
  stream: boolean = false
): Promise<void> {
  if (!engine) {
    send({ type: 'error', payload: { message: 'Engine not initialized', id } });
    return;
  }

  try {
    setStatus('generating');
    activeGenerationId = id;

    const messages: ChatCompletionMessageParam[] = [];

    if (systemPrompt) {
      messages.push({ role: 'system', content: systemPrompt });
    }

    messages.push({ role: 'user', content: prompt });

    if (stream) {
      // Streaming response
      const response = await engine.chat.completions.create({
        messages,
        temperature,
        max_tokens: maxTokens,
        stream: true,
        stream_options: { include_usage: true }
      });

      let fullText = '';

      for await (const chunk of response) {
        // Check if aborted
        if (activeGenerationId !== id) {
          send({ type: 'stream', payload: { id, token: '', done: true } });
          setStatus('ready', currentModelId || undefined);
          return;
        }

        const token = chunk.choices[0]?.delta?.content || '';
        fullText += token;

        send({ type: 'stream', payload: { id, token, done: false } });
      }

      // Send final result
      send({
        type: 'result',
        payload: {
          id,
          text: fullText
        }
      });
    } else {
      // Non-streaming response
      const response = await engine.chat.completions.create({
        messages,
        temperature,
        max_tokens: maxTokens
      });

      const text = response.choices[0]?.message?.content || '';
      const usage = response.usage
        ? {
            promptTokens: response.usage.prompt_tokens,
            completionTokens: response.usage.completion_tokens,
            totalTokens: response.usage.total_tokens
          }
        : undefined;

      send({
        type: 'result',
        payload: {
          id,
          text,
          usage
        }
      });
    }

    activeGenerationId = null;
    setStatus('ready', currentModelId || undefined);
  } catch (error) {
    activeGenerationId = null;
    const message = error instanceof Error ? error.message : 'Generation failed';
    send({ type: 'error', payload: { message, id } });
    setStatus('ready', currentModelId || undefined);
  }
}

/**
 * Handle abort request
 */
async function handleAbort(id: string): Promise<void> {
  if (activeGenerationId === id && engine) {
    try {
      await engine.interruptGenerate();
      activeGenerationId = null;
      setStatus('ready', currentModelId || undefined);
    } catch (error) {
      // Ignore abort errors, generation might have completed
    }
  }
}

/**
 * Main message handler
 */
self.onmessage = async (event: MessageEvent<WorkerIncomingMessage>) => {
  const { type, payload } = event.data;

  switch (type) {
    case 'init':
      await handleInit(payload.modelId);
      break;

    case 'generate':
      await handleGenerate(
        payload.id,
        payload.prompt,
        payload.systemPrompt,
        payload.maxTokens,
        payload.temperature,
        payload.stream
      );
      break;

    case 'abort':
      await handleAbort(payload.id);
      break;

    default:
      send({
        type: 'error',
        payload: { message: `Unknown message type: ${type}` }
      });
  }
};

// Signal that worker is ready
setStatus('idle');
