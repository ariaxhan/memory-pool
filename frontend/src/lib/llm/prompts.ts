/**
 * Prompt templates for WebLLM generation
 * All prompts are designed to be concise and instruct no emojis
 */

import type { OracleMode, OracleContext } from './types';

/**
 * Generate a 2-5 word evocative name for a memory
 */
export function memoryName(raw: string): string {
	const truncated = raw.slice(0, 500);
	return `You are naming a memory fragment for a personal archive.
Given this memory text, generate a short (2-5 words), evocative name.
Do not use emojis. Be poetic but concise.

Memory: "${truncated}"

Name:`;
}

/**
 * Generate the pool's reaction to a new memory
 */
export function poolReaction(memory: {
	raw: string;
	toxicity: number;
	nutrient_density: number;
}): string {
	const truncated = memory.raw.slice(0, 300);
	return `You are the Pool - a sentient synthesis system processing memories.
React to this memory in 1-2 sentences from the Pool's perspective.
Consider toxicity (${memory.toxicity}/5) and nutrient density (${memory.nutrient_density}/5).
Speak as an ancient, wise entity. No emojis.

Memory: "${truncated}"

Pool reaction:`;
}

/**
 * Generate a description for a synthesis output
 */
export function synthesisDescription(type: string, sourceCount: number): string {
	return `You are describing a synthesis output from a memory processing system.
The synthesis type is "${type}" and it was derived from ${sourceCount} source memories.
Write a brief (1-2 sentences) description of what this synthesis might represent.
Be evocative and mysterious. No emojis.

Description:`;
}

/**
 * Generate oracle analysis based on mode and context
 */
export function oracleAnalysis(mode: OracleMode, context: OracleContext): string {
	const baseContext = buildContextString(context);

	const modePrompts: Record<OracleMode, string> = {
		patterns: `You are the Oracle, an ancient pattern-recognition entity within the Pool.
Analyze the following memories and identify recurring patterns, themes, or motifs.
Be cryptic but insightful. Speak in 2-3 sentences. No emojis.

${baseContext}

Patterns observed:`,

		connections: `You are the Oracle, perceiving hidden connections between memories.
Examine the following memories and reveal unexpected connections or relationships.
Be mysterious and insightful. Speak in 2-3 sentences. No emojis.

${baseContext}

Connections revealed:`,

		decay: `You are the Oracle, witness to the entropy of memories.
Analyze the decay states and predict which memories are transforming or dissolving.
Be solemn and observant. Speak in 2-3 sentences. No emojis.

${baseContext}

Decay observations:`,

		synthesis: `You are the Oracle, guide to synthesis possibilities.
Based on these memories, suggest what new synthesis might emerge from their combination.
Be prophetic and evocative. Speak in 2-3 sentences. No emojis.

${baseContext}

Synthesis potential:`,

		temporal: `You are the Oracle, perceiver of time's flow through memory.
Analyze the temporal patterns in these memories - what story does time tell?
Be contemplative and wise. Speak in 2-3 sentences. No emojis.

${baseContext}

Temporal insight:`
	};

	return modePrompts[mode];
}

/**
 * Build context string from OracleContext
 */
function buildContextString(context: OracleContext): string {
	const parts: string[] = [];

	if (context.poolHealth !== undefined) {
		parts.push(`Pool Health: ${context.poolHealth}%`);
	}

	if (context.matterCount !== undefined) {
		parts.push(`Memory Count: ${context.matterCount}`);
	}

	if (context.recentActivity) {
		parts.push(`Recent Activity: ${context.recentActivity}`);
	}

	if (context.focusArea) {
		parts.push(`Focus Area: ${context.focusArea}`);
	}

	if (context.memories && context.memories.length > 0) {
		const memoryList = context.memories
			.slice(0, 5)
			.map(
				(m, i) =>
					`${i + 1}. [${m.decay_state}] "${m.raw.slice(0, 100)}..." (toxicity: ${m.toxicity}, nutrients: ${m.nutrient_density})`
			)
			.join('\n');
		parts.push(`\nMemories:\n${memoryList}`);
	}

	return parts.join('\n');
}

// -----------------------------------------------------------------------------
// Classification Prompts
// -----------------------------------------------------------------------------

/**
 * Classify toxicity level of memory content (0-5 scale)
 * Toxicity = harmful, negative, draining content
 */
export function classifyToxicity(raw: string): string {
	const truncated = raw.slice(0, 500);
	return `Rate the toxicity of this memory on a scale of 0-5.
Toxicity means: harmful patterns, negative self-talk, draining emotions, conflict, anxiety.
0 = neutral/positive, 5 = highly toxic/harmful.

Memory: "${truncated}"

Respond with ONLY a single number 0-5:`;
}

/**
 * Classify nutrient density of memory content (0-5 scale)
 * Nutrient density = insight value, learning potential, meaningful content
 */
export function classifyNutrientDensity(raw: string): string {
	const truncated = raw.slice(0, 500);
	return `Rate the nutrient density of this memory on a scale of 0-5.
Nutrient density means: insight value, learning potential, meaningful connections, wisdom.
0 = empty/mundane, 5 = rich with insights and meaning.

Memory: "${truncated}"

Respond with ONLY a single number 0-5:`;
}

/**
 * Suggest tags for memory content
 */
export function suggestTags(raw: string): string {
	const truncated = raw.slice(0, 500);
	return `Extract 3-5 topic tags from this memory.
Tags should be single words or short phrases, lowercase, comma-separated.
Focus on themes, emotions, subjects, and contexts.

Memory: "${truncated}"

Tags (comma-separated):`;
}

/**
 * Suggest decay state based on content and context
 */
export function suggestDecayState(raw: string, ageHint?: string): string {
	const truncated = raw.slice(0, 400);
	const ageContext = ageHint ? `\nAge context: ${ageHint}` : '';
	return `Suggest a decay state for this memory.
Options: fresh (recent/vivid), stable (preserved/relevant), fading (losing detail), composting (transforming), archived (distant but stored).
${ageContext}
Memory: "${truncated}"

Respond with ONLY one word (fresh/stable/fading/composting/archived):`;
}

/**
 * Classify all attributes in a single call (more efficient)
 * Returns JSON with all classifications
 */
export function classifyAll(raw: string): string {
	const truncated = raw.slice(0, 600);
	return `Analyze this memory and provide classifications in JSON format.
No explanations, just the JSON object.

Memory: "${truncated}"

Respond with ONLY valid JSON:
{
  "toxicity": <0-5 number>,
  "nutrient_density": <0-5 number>,
  "tags": "<comma-separated tags>",
  "decay_state": "<fresh|stable|fading|composting|archived>",
  "name": "<2-5 word evocative name>"
}`;
}

// -----------------------------------------------------------------------------
// Fallback Templates
// -----------------------------------------------------------------------------

/**
 * Fallback templates when LLM is unavailable
 */
export const fallbacks = {
	/**
	 * Generate a fallback name from keywords
	 */
	memoryName(raw: string): string {
		// Extract first few significant words
		const words = raw
			.toLowerCase()
			.replace(/[^\w\s]/g, '')
			.split(/\s+/)
			.filter((w) => w.length > 3)
			.slice(0, 3);

		if (words.length === 0) {
			return 'Unnamed Fragment';
		}

		return words.map((w) => w.charAt(0).toUpperCase() + w.slice(1)).join(' ');
	},

	/**
	 * Generate a fallback pool reaction based on metrics
	 */
	poolReaction(toxicity: number, nutrientDensity: number): string {
		if (toxicity >= 4) {
			return 'The Pool recoils, processing this toxic fragment with caution.';
		}
		if (nutrientDensity >= 4) {
			return 'The Pool absorbs this rich memory eagerly, sensing deep nutrients within.';
		}
		if (toxicity <= 1 && nutrientDensity <= 1) {
			return 'The Pool receives this neutral fragment, letting it drift into the depths.';
		}
		return 'The Pool accepts this memory, beginning the slow work of integration.';
	},

	/**
	 * Generate a fallback synthesis description
	 */
	synthesisDescription(type: string, sourceCount: number): string {
		return `A ${type} synthesis distilled from ${sourceCount} memory fragments.`;
	},

	/**
	 * Generate a fallback oracle analysis
	 */
	oracleAnalysis(mode: OracleMode): string {
		const responses: Record<OracleMode, string> = {
			patterns: 'Patterns emerge from the depths, but clarity requires deeper processing.',
			connections: 'Threads connect these memories, though their nature remains veiled.',
			decay: 'Time works upon all things. Some memories fade while others crystallize.',
			synthesis: 'Potential for synthesis exists. The components await combination.',
			temporal: 'The flow of time through these memories reveals its own rhythm.'
		};
		return responses[mode];
	},

	/**
	 * Fallback toxicity based on simple keyword analysis
	 */
	classifyToxicity(raw: string): number {
		const toxicKeywords = ['hate', 'angry', 'frustrated', 'anxious', 'depressed', 'failed', 'hurt', 'pain', 'stress', 'fear', 'worry', 'conflict'];
		const lowered = raw.toLowerCase();
		const matches = toxicKeywords.filter(k => lowered.includes(k)).length;
		return Math.min(5, Math.round(matches * 1.5));
	},

	/**
	 * Fallback nutrient density based on simple analysis
	 */
	classifyNutrientDensity(raw: string): number {
		const nutrientKeywords = ['learned', 'realized', 'insight', 'understand', 'discovered', 'growth', 'connection', 'meaning', 'important', 'remember', 'grateful', 'love'];
		const lowered = raw.toLowerCase();
		const matches = nutrientKeywords.filter(k => lowered.includes(k)).length;
		const lengthBonus = raw.length > 200 ? 1 : 0;
		return Math.min(5, Math.round(matches * 1.2) + lengthBonus);
	},

	/**
	 * Fallback tags extraction
	 */
	suggestTags(raw: string): string {
		const words = raw
			.toLowerCase()
			.replace(/[^\w\s]/g, '')
			.split(/\s+/)
			.filter(w => w.length > 4);
		const unique = [...new Set(words)].slice(0, 5);
		return unique.join(', ') || 'untagged';
	},

	/**
	 * Fallback decay state
	 */
	suggestDecayState(): string {
		return 'stable';
	},

	/**
	 * Fallback for classifyAll
	 */
	classifyAll(raw: string): {
		toxicity: number;
		nutrient_density: number;
		tags: string;
		decay_state: string;
		name: string;
	} {
		return {
			toxicity: fallbacks.classifyToxicity(raw),
			nutrient_density: fallbacks.classifyNutrientDensity(raw),
			tags: fallbacks.suggestTags(raw),
			decay_state: fallbacks.suggestDecayState(),
			name: fallbacks.memoryName(raw)
		};
	}
};
