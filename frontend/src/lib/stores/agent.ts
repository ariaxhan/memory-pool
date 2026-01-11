/**
 * Agent store - manages Claude Agent SDK conversation state
 *
 * Features:
 * - SSE streaming message handling
 * - Tool preset selection
 * - Memory context injection
 * - Error handling
 */

import { writable, get } from 'svelte/store';
import type {
  AgentState,
  AgentMessage,
  ToolPreset,
  AgentQueryRequest
} from '$lib/types/agent';

const initialState: AgentState = {
  messages: [],
  loading: false,
  error: null,
  currentPreset: 'read_only',
  sessionId: null,
  streaming: false
};

export const agentState = writable<AgentState>(initialState);

// Derived stores for convenience
export const agentMessages = {
  subscribe: (fn: (value: AgentMessage[]) => void) => {
    return agentState.subscribe(state => fn(state.messages));
  }
};

export const agentLoading = {
  subscribe: (fn: (value: boolean) => void) => {
    return agentState.subscribe(state => fn(state.loading));
  }
};

export const agentError = {
  subscribe: (fn: (value: string | null) => void) => {
    return agentState.subscribe(state => fn(state.error));
  }
};

/**
 * Set the current tool preset
 */
export function setPreset(preset: ToolPreset): void {
  agentState.update(s => ({ ...s, currentPreset: preset }));
}

/**
 * Clear all agent messages
 */
export function clearAgent(): void {
  agentState.update(s => ({
    ...s,
    messages: [],
    error: null,
    sessionId: null
  }));
}

/**
 * Send a query to the agent with SSE streaming
 */
export async function agentQuery(
  prompt: string,
  options: {
    preset?: ToolPreset;
    memoryContext?: string[];
    systemPrompt?: string;
  } = {}
): Promise<void> {
  const state = get(agentState);

  agentState.update(s => ({
    ...s,
    loading: true,
    streaming: true,
    error: null
  }));

  // Add user message
  const userMessage: AgentMessage = {
    type: 'assistant',
    content: [{ type: 'text', text: `> ${prompt}` }]
  };
  agentState.update(s => ({
    ...s,
    messages: [...s.messages, userMessage]
  }));

  const request: AgentQueryRequest = {
    prompt,
    preset: options.preset || state.currentPreset,
    memoryContext: options.memoryContext,
    systemPrompt: options.systemPrompt
  };

  try {
    const response = await fetch('/api/agent', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(request)
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.error || `Request failed: ${response.status}`);
    }

    const reader = response.body?.getReader();
    if (!reader) {
      throw new Error('No response body');
    }

    const decoder = new TextDecoder();
    let buffer = '';

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });

      // Process complete SSE events
      const lines = buffer.split('\n\n');
      buffer = lines.pop() || '';

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          const data = line.slice(6);
          try {
            const message = JSON.parse(data);

            if (message.type === 'done') {
              continue;
            }

            if (message.type === 'error') {
              agentState.update(s => ({
                ...s,
                error: message.error?.message || 'Unknown error'
              }));
              continue;
            }

            // Add message to store
            agentState.update(s => ({
              ...s,
              messages: [...s.messages, message as AgentMessage]
            }));

            // Extract session ID from system init message
            if (message.type === 'system' && message.subtype === 'init') {
              agentState.update(s => ({
                ...s,
                sessionId: message.session_id
              }));
            }
          } catch {
            // Skip invalid JSON
          }
        }
      }
    }
  } catch (error) {
    const errorMessage = error instanceof Error ? error.message : 'Failed to query agent';
    agentState.update(s => ({ ...s, error: errorMessage }));
  } finally {
    agentState.update(s => ({
      ...s,
      loading: false,
      streaming: false
    }));
  }
}

/**
 * Format agent message for display
 */
export function formatAgentMessage(message: AgentMessage): string {
  switch (message.type) {
    case 'assistant':
      if (typeof message.content === 'string') {
        return message.content;
      }
      return message.content
        .map(block => {
          if (block.type === 'text') return block.text;
          if (block.type === 'tool_use') return `[Tool: ${block.name}]`;
          return '';
        })
        .join('\n');

    case 'tool_call':
      return `Executing: ${message.tool_name}`;

    case 'tool_result':
      const preview = message.result.slice(0, 200);
      return `Result from ${message.tool_name}: ${preview}${message.result.length > 200 ? '...' : ''}`;

    case 'error':
      return `Error: ${message.error.message}`;

    case 'system':
      if (message.subtype === 'init') return 'Session started';
      if (message.subtype === 'completion') return 'Task completed';
      return message.message || 'System message';

    default:
      return JSON.stringify(message);
  }
}

/**
 * Get message type for styling
 */
export function getMessageType(message: AgentMessage): 'user' | 'assistant' | 'tool' | 'error' | 'system' {
  switch (message.type) {
    case 'assistant':
      // Check if this is our user message marker
      if (typeof message.content !== 'string' &&
          message.content.length === 1 &&
          message.content[0].type === 'text' &&
          message.content[0].text.startsWith('> ')) {
        return 'user';
      }
      return 'assistant';
    case 'tool_call':
    case 'tool_result':
      return 'tool';
    case 'error':
      return 'error';
    case 'system':
      return 'system';
    default:
      return 'assistant';
  }
}
