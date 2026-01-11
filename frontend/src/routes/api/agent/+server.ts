/**
 * SvelteKit server route for Claude Agent SDK
 * Handles agent queries with SSE streaming
 */

import { query } from '@anthropic-ai/claude-agent-sdk';
import type { RequestHandler } from './$types';
import { env } from '$env/dynamic/private';
import type { ToolPreset } from '$lib/types/agent';

const TOOL_CONFIGS: Record<ToolPreset, string[]> = {
  read_only: ['Read', 'Glob', 'Grep'],
  data_ops: ['Read', 'Write', 'Edit', 'Glob', 'Grep'],
  full: ['Read', 'Write', 'Edit', 'Bash', 'Glob', 'Grep', 'WebSearch', 'WebFetch']
};

const DEFAULT_SYSTEM_PROMPT = `You are an AI assistant integrated with the Memory Pool system.

The Memory Pool is a personal memory archaeology system where:
- Memories are stored as "matter" in CSV files
- Each memory has: id, timestamp, source_type, raw text, layers (work|self|relational|environmental|financial), tags, toxicity (0-5), nutrient_density (0-5), decay_state
- Syntheses are processed insights derived from memories
- The pool has health states: thriving, stressed, traumatized, dissociated

Key files:
- data/memory_matter.csv - All memories
- data/synthesis_outputs.csv - Processed insights
- data/pool_states.csv - Health snapshots

When analyzing memories, consider:
- Toxicity indicates emotional pain
- Nutrient density indicates insight value
- Tags with "pattern:" prefix indicate recurring behaviors
- Layers categorize life domains

Be thoughtful and insightful. Help the user understand their patterns and growth.`;

export const POST: RequestHandler = async ({ request }) => {
  const apiKey = env.ANTHROPIC_API_KEY;

  if (!apiKey) {
    return new Response(
      JSON.stringify({ error: 'ANTHROPIC_API_KEY not configured. Add it to your .env file.' }),
      { status: 500, headers: { 'Content-Type': 'application/json' } }
    );
  }

  const body = await request.json();
  const { prompt, preset = 'read_only', systemPrompt, memoryContext } = body as {
    prompt: string;
    preset?: ToolPreset;
    systemPrompt?: string;
    memoryContext?: string[];
  };

  if (!prompt) {
    return new Response(
      JSON.stringify({ error: 'prompt is required' }),
      { status: 400, headers: { 'Content-Type': 'application/json' } }
    );
  }

  const tools = TOOL_CONFIGS[preset] || TOOL_CONFIGS.read_only;

  // Build full prompt with memory context if provided
  let fullPrompt = prompt;
  if (memoryContext && memoryContext.length > 0) {
    fullPrompt = `Context memory IDs: ${memoryContext.join(', ')}\n\n${prompt}`;
  }

  // Prepend system prompt to the user prompt since SDK doesn't have direct systemPrompt option
  const finalPrompt = systemPrompt
    ? `[System context: ${systemPrompt || DEFAULT_SYSTEM_PROMPT}]\n\n${fullPrompt}`
    : `[System context: ${DEFAULT_SYSTEM_PROMPT}]\n\n${fullPrompt}`;

  // Create SSE stream
  const stream = new ReadableStream({
    async start(controller) {
      const encoder = new TextEncoder();

      const sendEvent = (data: unknown) => {
        controller.enqueue(encoder.encode(`data: ${JSON.stringify(data)}\n\n`));
      };

      try {
        const response = query({
          prompt: finalPrompt,
          options: {
            cwd: '/Users/ariaxhan/Documents/memory-pool',
            tools: tools,
            allowedTools: tools,
            env: {
              ANTHROPIC_API_KEY: apiKey
            }
          }
        });

        for await (const message of response) {
          sendEvent(message);
        }

        sendEvent({ type: 'done' });
      } catch (error) {
        const errorMessage = error instanceof Error ? error.message : 'Unknown error';
        sendEvent({ type: 'error', error: { message: errorMessage } });
      } finally {
        controller.close();
      }
    }
  });

  return new Response(stream, {
    headers: {
      'Content-Type': 'text/event-stream',
      'Cache-Control': 'no-cache',
      'Connection': 'keep-alive'
    }
  });
};
