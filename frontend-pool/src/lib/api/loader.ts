/**
 * Data loading orchestration
 * Fetches all pool data and updates state
 * Falls back to mock data when backend unavailable
 */

import { api } from './client';
import type { ApiMatter, ApiSynthesis, ApiPoolState, ApiPeopleResponse, MatterCreateRequest } from './types';
import { transformMatter, transformSynthesis, transformPoolState } from './transforms';
import { pool } from '$lib/state/pool.svelte';
import { generateMockMemories, generateMockOutputs, generateMockHealth, generateMockPeople } from './mock';

// Set to true to force mock data (development without backend)
const FORCE_MOCK = false;

export async function loadPoolData(): Promise<void> {
	pool.loading = true;
	pool.error = null;

	if (FORCE_MOCK) {
		await loadMockData();
		return;
	}

	try {
		// Fetch all data in parallel
		const [matterResult, synthesisResult, poolStateResult, peopleResult] = await Promise.allSettled(
			[
				api.get<ApiMatter[]>('/matter'),
				api.get<ApiSynthesis[]>('/synthesis'),
				api.get<ApiPoolState>('/pool/state'),
				api.get<ApiPeopleResponse>('/settings/people')
			]
		);

		// Process matter
		if (matterResult.status === 'fulfilled') {
			pool.memories = matterResult.value.map((m, i) => transformMatter(m, i));
		} else {
			console.warn('Failed to load matter:', matterResult.reason);
		}

		// Process synthesis
		if (synthesisResult.status === 'fulfilled') {
			pool.outputs = synthesisResult.value.map((s, i) => transformSynthesis(s, i));
		} else {
			console.warn('Failed to load synthesis:', synthesisResult.reason);
		}

		// Process pool state
		if (poolStateResult.status === 'fulfilled') {
			pool.health = transformPoolState(poolStateResult.value);
		} else {
			console.warn('Failed to load pool state:', poolStateResult.reason);
		}

		// Process people
		if (peopleResult.status === 'fulfilled') {
			pool.people = peopleResult.value.people;
		} else {
			console.warn('Failed to load people:', peopleResult.reason);
		}

		// Check if all failed - fall back to mock
		const allFailed = [matterResult, synthesisResult, poolStateResult, peopleResult].every(
			(r) => r.status === 'rejected'
		);

		if (allFailed) {
			console.warn('All API calls failed, falling back to mock data');
			await loadMockData();
		}
	} catch (e) {
		const message = e instanceof Error ? e.message : 'Unknown error';
		console.error('Pool data load error:', e);
		console.warn('Falling back to mock data');
		await loadMockData();
	} finally {
		pool.loading = false;
	}
}

async function loadMockData(): Promise<void> {
	// Simulate network delay for realistic feel
	await new Promise((r) => setTimeout(r, 600));

	pool.memories = generateMockMemories(40);
	pool.outputs = generateMockOutputs(10);
	pool.health = generateMockHealth();
	pool.people = generateMockPeople();
	pool.loading = false;
}

export async function refreshMatter(): Promise<void> {
	try {
		const matter = await api.get<ApiMatter[]>('/matter');
		pool.memories = matter.map((m, i) => transformMatter(m, i));
	} catch (e) {
		console.error('Failed to refresh matter:', e);
	}
}

export async function refreshSynthesis(): Promise<void> {
	try {
		const synthesis = await api.get<ApiSynthesis[]>('/synthesis');
		pool.outputs = synthesis.map((s, i) => transformSynthesis(s, i));
	} catch (e) {
		console.error('Failed to refresh synthesis:', e);
	}
}

export async function refreshHealth(): Promise<void> {
	try {
		const state = await api.get<ApiPoolState>('/pool/state');
		pool.health = transformPoolState(state);
	} catch (e) {
		console.error('Failed to refresh health:', e);
	}
}

/**
 * Feed a new memory to the pool
 */
export async function feedMemory(rawText: string): Promise<{ success: boolean; id?: string; error?: string }> {
	try {
		const today = new Date().toISOString().split('T')[0];
		const payload: MatterCreateRequest = {
			timestamp_actual: today,
			timestamp_confidence: 'exact',
			source_type: 'pool-feed',
			raw: rawText,
			layers: 'self',
			tags: '',
			toxicity: 0,
			nutrient_density: 3,
			decay_state: 'fresh'
		};

		const result = await api.post<ApiMatter>('/matter', payload);

		// Add the new memory to the pool state
		const newMemory = transformMatter(result, pool.memories.length);
		pool.memories = [...pool.memories, newMemory];

		return { success: true, id: result.id };
	} catch (e) {
		const message = e instanceof Error ? e.message : 'Failed to feed memory';
		console.error('Feed memory error:', e);
		return { success: false, error: message };
	}
}

/**
 * Ask the oracle a question - uses pool insights for LLM-powered analysis
 */
export async function askOracle(
	query: string,
	mode: 'patterns' | 'temporal' | 'relational' = 'patterns'
): Promise<{ success: boolean; response?: string; error?: string }> {
	try {
		// Get LLM-generated pool insights - this works and returns meaningful analysis
		const insights = await api.get<{
			health: string;
			patterns: string;
			actions: string;
		}>('/pool/insights');

		// Return the appropriate insight based on mode
		let response: string;
		if (mode === 'patterns') {
			response = insights.patterns || insights.health;
		} else if (mode === 'temporal') {
			response = insights.health;
		} else {
			response = insights.actions || insights.patterns;
		}

		// If user asked a specific question, prepend context
		if (query.trim()) {
			response = `Reflecting on your question: "${query}"\n\n${response}`;
		}

		return { success: true, response };
	} catch (e) {
		// Fallback to oracle stats for basic analysis
		try {
			const stats = await api.get<{ patterns: Array<{ tag: string; count: number }> }>('/oracle/stats');
			const topPatterns = stats.patterns.slice(0, 5).map(p => `${p.tag} (${p.count})`).join(', ');
			return {
				success: true,
				response: `The pool reveals these recurring patterns: ${topPatterns}. These themes weave through your memories, forming the currents of your experience.`
			};
		} catch {
			const message = e instanceof Error ? e.message : 'The pool is silent...';
			console.error('Oracle query error:', e);
			return { success: false, error: message };
		}
	}
}
