/**
 * TypeScript types for Claude Agent SDK integration
 */

export type ToolPreset = 'read_only' | 'data_ops' | 'full';

export interface AgentConfig {
  preset: ToolPreset;
  systemPrompt?: string;
  workingDirectory?: string;
  memoryContext?: string[];
}

export interface AgentTextBlock {
  type: 'text';
  text: string;
}

export interface AgentToolUseBlock {
  type: 'tool_use';
  id: string;
  name: string;
  input: Record<string, unknown>;
}

export type AgentContentBlock = AgentTextBlock | AgentToolUseBlock;

export interface AgentAssistantMessage {
  type: 'assistant';
  content: AgentContentBlock[] | string;
}

export interface AgentToolCallMessage {
  type: 'tool_call';
  tool_name: string;
  input: Record<string, unknown>;
}

export interface AgentToolResultMessage {
  type: 'tool_result';
  tool_name: string;
  result: string;
}

export interface AgentErrorMessage {
  type: 'error';
  error: {
    type?: string;
    message: string;
    tool?: string;
  };
}

export interface AgentSystemMessage {
  type: 'system';
  subtype: 'init' | 'completion' | 'info';
  session_id?: string;
  message?: string;
}

export type AgentMessage =
  | AgentAssistantMessage
  | AgentToolCallMessage
  | AgentToolResultMessage
  | AgentErrorMessage
  | AgentSystemMessage;

export interface AgentQueryRequest {
  prompt: string;
  preset: ToolPreset;
  memoryContext?: string[];
  systemPrompt?: string;
}

export interface AgentQueryResponse {
  sessionId: string;
  messages: AgentMessage[];
  completed: boolean;
  error?: string;
}

export interface AgentState {
  messages: AgentMessage[];
  loading: boolean;
  error: string | null;
  currentPreset: ToolPreset;
  sessionId: string | null;
  streaming: boolean;
}

export const TOOL_PRESETS: Record<ToolPreset, {
  label: string;
  description: string;
  tools: string[];
}> = {
  read_only: {
    label: 'Read Only',
    description: 'Safe analysis - can read files and search',
    tools: ['Read', 'Glob', 'Grep']
  },
  data_ops: {
    label: 'Data Ops',
    description: 'Can modify CSV files and project data',
    tools: ['Read', 'Write', 'Edit', 'Glob', 'Grep']
  },
  full: {
    label: 'Full Access',
    description: 'Full system access including bash and web',
    tools: ['Read', 'Write', 'Edit', 'Bash', 'Glob', 'Grep', 'WebSearch', 'WebFetch']
  }
};
