/**
 * Chat store - manages conversation state with LLM
 *
 * Features:
 * - Slash commands (/help, /search, /memory, etc.)
 * - @ mentions for context (@person:name, @toxic, etc.)
 * - Smart context injection
 * - Session focus filters
 * - Context visibility
 */
import { writable, get } from 'svelte/store';
import { api } from '$lib/api/client';

export interface ChatMessage {
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp: string;
  type?: 'chat' | 'command' | 'error' | 'clear';
  data?: unknown;
  contextUsed?: ContextUsed;
}

export interface GuidedPrompt {
  key: string;
  label: string;
  description: string;
  params: string[];
  template: string;
}

export interface ContextMemory {
  id: string;
  date: string;
  layers: string;
  toxicity: number;
  nutrient: number;
  preview: string;
}

export interface ContextSynthesis {
  id: string;
  type: string;
  label: string;
}

export interface ContextUsed {
  memory_count: number;
  synthesis_count: number;
  pool_health: string;
  filters_applied?: {
    analysis?: Record<string, unknown>;
    mentions?: Record<string, unknown>;
    mention_filters?: Record<string, unknown>;
    session_focus?: Record<string, unknown>;
  };
  details?: {
    memories: ContextMemory[];
    syntheses: ContextSynthesis[];
    total_memories: number;
    total_syntheses: number;
  };
}

export interface SlashCommand {
  name: string;
  description: string;
  usage: string;
  args: string[];
}

export interface ContextData {
  people: string[];
  layers: string[];
  tags: string[];
  memory_ids: string[];
  synthesis_ids: string[];
}

export interface AutocompleteSuggestion {
  type: 'command' | 'mention';
  value: string;
  display: string;
  description: string;
}

// Session ID for focus persistence
const SESSION_ID = `session_${Date.now()}`;

// Stores
export const chatMessages = writable<ChatMessage[]>([]);
export const chatLoading = writable(false);
export const chatError = writable<string | null>(null);
export const chatAvailable = writable(true);
export const guidedPrompts = writable<GuidedPrompt[]>([]);
export const lastContext = writable<ContextUsed | null>(null);
export const slashCommands = writable<SlashCommand[]>([]);
export const sessionFocus = writable<Record<string, unknown> | null>(null);
export const contextData = writable<ContextData | null>(null);
export const showContextPanel = writable(false);

/**
 * Check if chat service is available (Ollama running)
 */
export async function checkChatStatus(): Promise<boolean> {
  try {
    const status = await api.getChatStatus();
    chatAvailable.set(status.available);
    return status.available;
  } catch {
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
  } catch {
    console.error('Failed to load guided prompts');
    guidedPrompts.set([]);
  }
}

/**
 * Load available slash commands
 */
export async function loadSlashCommands(): Promise<void> {
  try {
    const response = await api.getSlashCommands();
    slashCommands.set(response.commands || []);
  } catch {
    console.error('Failed to load slash commands');
    slashCommands.set([]);
  }
}

/**
 * Load context data for autocomplete
 */
export async function loadContextData(): Promise<void> {
  try {
    const data = await api.getContextData();
    contextData.set(data);
  } catch {
    console.error('Failed to load context data');
    contextData.set(null);
  }
}

/**
 * Get autocomplete suggestions based on current input
 */
export function getAutocompleteSuggestions(input: string): AutocompleteSuggestion[] {
  const suggestions: AutocompleteSuggestion[] = [];

  // Check for slash commands
  if (input.startsWith('/')) {
    const typed = input.slice(1).toLowerCase().split(/\s/)[0];
    if (!input.includes(' ')) {
      const commands = get(slashCommands);
      const matching = commands
        .filter(cmd => cmd.name.toLowerCase().startsWith(typed))
        .slice(0, 6);

      for (const cmd of matching) {
        suggestions.push({
          type: 'command',
          value: `/${cmd.name}`,
          display: `/${cmd.name}`,
          description: cmd.description
        });
      }
    }
    return suggestions;
  }

  // Check for @ mentions
  const atIndex = input.lastIndexOf('@');
  if (atIndex !== -1) {
    const afterAt = input.slice(atIndex + 1).toLowerCase();
    const data = get(contextData);

    // If just typed @, show all mention types
    if (afterAt === '') {
      return [
        { type: 'mention', value: '@person:', display: '@person:', description: 'Filter by person' },
        { type: 'mention', value: '@layer:', display: '@layer:', description: 'Filter by layer' },
        { type: 'mention', value: '@tag:', display: '@tag:', description: 'Filter by tag' },
        { type: 'mention', value: '@mm:', display: '@mm:', description: 'Attach specific memory' },
        { type: 'mention', value: '@toxic', display: '@toxic', description: 'High-toxicity memories' },
        { type: 'mention', value: '@growth', display: '@growth', description: 'High-nutrient memories' },
        { type: 'mention', value: '@recent', display: '@recent', description: 'Recent memories only' },
      ];
    }

    // Match mention type
    if (afterAt.startsWith('person:') && data?.people) {
      const personTyped = afterAt.slice(7);
      const matching = data.people
        .filter(p => p.toLowerCase().startsWith(personTyped))
        .slice(0, 5);
      for (const p of matching) {
        suggestions.push({
          type: 'mention',
          value: `@person:${p.toLowerCase()}`,
          display: `@person:${p}`,
          description: `Filter by ${p}`
        });
      }
    } else if (afterAt.startsWith('layer:') && data?.layers) {
      const layerTyped = afterAt.slice(6);
      const matching = data.layers
        .filter(l => l.toLowerCase().startsWith(layerTyped))
        .slice(0, 5);
      for (const l of matching) {
        suggestions.push({
          type: 'mention',
          value: `@layer:${l}`,
          display: `@layer:${l}`,
          description: `Filter by ${l} layer`
        });
      }
    } else if (afterAt.startsWith('tag:') && data?.tags) {
      const tagTyped = afterAt.slice(4);
      const matching = data.tags
        .filter(t => t.toLowerCase().startsWith(tagTyped))
        .slice(0, 5);
      for (const t of matching) {
        suggestions.push({
          type: 'mention',
          value: `@tag:${t}`,
          display: `@tag:${t}`,
          description: `Filter by tag`
        });
      }
    } else if (afterAt.startsWith('mm:') && data?.memory_ids) {
      const idTyped = afterAt.slice(3);
      const matching = data.memory_ids
        .filter(id => id.replace('mm_', '').startsWith(idTyped))
        .slice(0, 5);
      for (const id of matching) {
        suggestions.push({
          type: 'mention',
          value: `@mm:${id.replace('mm_', '')}`,
          display: `@mm:${id.replace('mm_', '')}`,
          description: `Attach ${id}`
        });
      }
    } else if (afterAt.startsWith('so:') && data?.synthesis_ids) {
      const idTyped = afterAt.slice(3);
      const matching = data.synthesis_ids
        .filter(id => id.replace('so_', '').startsWith(idTyped))
        .slice(0, 5);
      for (const id of matching) {
        suggestions.push({
          type: 'mention',
          value: `@so:${id.replace('so_', '')}`,
          display: `@so:${id.replace('so_', '')}`,
          description: `Attach ${id}`
        });
      }
    } else {
      // Match mention type prefix
      const mentionTypes = [
        { prefix: 'person', value: '@person:', desc: 'Filter by person' },
        { prefix: 'layer', value: '@layer:', desc: 'Filter by layer' },
        { prefix: 'tag', value: '@tag:', desc: 'Filter by tag' },
        { prefix: 'mm', value: '@mm:', desc: 'Attach specific memory' },
        { prefix: 'so', value: '@so:', desc: 'Attach synthesis' },
        { prefix: 'toxic', value: '@toxic', desc: 'High-toxicity memories' },
        { prefix: 'growth', value: '@growth', desc: 'High-nutrient memories' },
        { prefix: 'recent', value: '@recent', desc: 'Recent memories only' },
      ];

      for (const mt of mentionTypes) {
        if (mt.prefix.startsWith(afterAt)) {
          suggestions.push({
            type: 'mention',
            value: mt.value,
            display: mt.value,
            description: mt.desc
          });
        }
      }
    }
  }

  return suggestions.slice(0, 8);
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
    timestamp: new Date().toISOString(),
    type: 'chat'
  };

  chatMessages.update(msgs => [...msgs, userMessage]);

  try {
    // Get current messages for context
    const currentMessages = get(chatMessages);

    // Send to API with session ID
    const response = await api.chat(
      currentMessages.map(m => ({ role: m.role, content: m.content })),
      contextFilter,
      20,
      SESSION_ID
    );

    // Handle different response types
    if (response.type === 'clear') {
      // Clear chat on /clear command
      chatMessages.set([]);
      lastContext.set(null);
      return;
    }

    // Add response as assistant/system message
    const responseMessage: ChatMessage = {
      role: response.type === 'command' ? 'system' : 'assistant',
      content: response.response,
      timestamp: response.generated_at,
      type: response.type || 'chat',
      data: response.data,
      contextUsed: response.context_used
    };

    chatMessages.update(msgs => [...msgs, responseMessage]);

    if (response.context_used) {
      lastContext.set(response.context_used);
    }

    // Update session focus if it changed
    if (response.context_used?.filters_applied?.session_focus) {
      sessionFocus.set(response.context_used.filters_applied.session_focus as Record<string, unknown>);
    }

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
      timestamp: new Date().toISOString(),
      type: 'chat'
    };

    // Add the response as assistant message
    const assistantMessage: ChatMessage = {
      role: 'assistant',
      content: response.response,
      timestamp: response.generated_at,
      type: 'chat',
      contextUsed: response.context_used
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

/**
 * Toggle context panel visibility
 */
export function toggleContextPanel(): void {
  showContextPanel.update(v => !v);
}

/**
 * Format context info for display
 */
export function formatContextInfo(context: ContextUsed | null): string {
  if (!context) return '';

  const parts = [
    `${context.memory_count} memories`,
    `${context.synthesis_count} syntheses`
  ];

  if (context.filters_applied?.session_focus) {
    const focus = context.filters_applied.session_focus;
    const focusKeys = Object.keys(focus);
    if (focusKeys.length > 0) {
      parts.push(`focused on ${focusKeys.join(', ')}`);
    }
  }

  if (context.filters_applied?.mentions) {
    const mentions = context.filters_applied.mentions;
    const mentionKeys = Object.keys(mentions);
    if (mentionKeys.length > 0) {
      parts.push(`@ ${mentionKeys.join(', ')}`);
    }
  }

  return parts.join(' | ');
}
