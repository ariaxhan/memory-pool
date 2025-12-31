/**
 * Chat store - manages conversation state with LLM
 */
import { writable } from 'svelte/store';
import { api } from '$lib/api/client';

export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
}

export interface GuidedPrompt {
  key: string;
  label: string;
  description: string;
  params: string[];
  template: string;
}

export interface ChatContext {
  memory_count: number;
  synthesis_count: number;
  pool_health: string;
  filters_applied?: Record<string, unknown>;
}

// Stores
export const chatMessages = writable<ChatMessage[]>([]);
export const chatLoading = writable(false);
export const chatError = writable<string | null>(null);
export const chatAvailable = writable(true);
export const guidedPrompts = writable<GuidedPrompt[]>([]);
export const lastContext = writable<ChatContext | null>(null);

/**
 * Check if chat service is available (Ollama running)
 */
export async function checkChatStatus(): Promise<boolean> {
  try {
    const status = await api.getChatStatus();
    chatAvailable.set(status.available);
    return status.available;
  } catch (error) {
    chatAvailable.set(false);
    return false;
  }
}

/**
 * Load guided prompts from API
 */
export async function loadGuidedPrompts(): Promise<void> {
  try {
    const response = await api.getGuidedPrompts();
    guidedPrompts.set(response.prompts || []);
  } catch (error) {
    console.error('Failed to load guided prompts:', error);
    guidedPrompts.set([]);
  }
}

/**
 * Send a message and get a response
 */
export async function sendMessage(
  content: string,
  contextFilter?: Record<string, unknown>
): Promise<void> {
  if (!content.trim()) return;

  chatLoading.set(true);
  chatError.set(null);

  // Add user message immediately
  const userMessage: ChatMessage = {
    role: 'user',
    content: content.trim(),
    timestamp: new Date().toISOString()
  };

  chatMessages.update(msgs => [...msgs, userMessage]);

  try {
    // Get current messages for context
    let currentMessages: ChatMessage[] = [];
    chatMessages.subscribe(msgs => currentMessages = msgs)();

    // Send to API
    const response = await api.chat(
      currentMessages.map(m => ({ role: m.role, content: m.content })),
      contextFilter
    );

    // Add assistant response
    const assistantMessage: ChatMessage = {
      role: 'assistant',
      content: response.response,
      timestamp: response.generated_at
    };

    chatMessages.update(msgs => [...msgs, assistantMessage]);
    lastContext.set(response.context_used);

  } catch (error) {
    const errorMsg = error instanceof Error ? error.message : 'Failed to send message';
    chatError.set(errorMsg);

    // Remove the user message if we failed
    chatMessages.update(msgs => msgs.slice(0, -1));
  } finally {
    chatLoading.set(false);
  }
}

/**
 * Run a guided prompt
 */
export async function runGuidedPrompt(
  promptKey: string,
  params: Record<string, string>
): Promise<void> {
  chatLoading.set(true);
  chatError.set(null);

  try {
    const response = await api.runGuidedPrompt(promptKey, params);

    // Add the prompt as a user message
    const userMessage: ChatMessage = {
      role: 'user',
      content: response.prompt_used,
      timestamp: new Date().toISOString()
    };

    // Add the response as assistant message
    const assistantMessage: ChatMessage = {
      role: 'assistant',
      content: response.response,
      timestamp: response.generated_at
    };

    chatMessages.update(msgs => [...msgs, userMessage, assistantMessage]);
    lastContext.set(response.context_used);

  } catch (error) {
    const errorMsg = error instanceof Error ? error.message : 'Failed to run guided prompt';
    chatError.set(errorMsg);
  } finally {
    chatLoading.set(false);
  }
}

/**
 * Clear chat history
 */
export function clearChat(): void {
  chatMessages.set([]);
  chatError.set(null);
  lastContext.set(null);
}
