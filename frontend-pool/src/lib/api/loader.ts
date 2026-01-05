/**
 * Data loading orchestration
 * Fetches all pool data and updates state
 */

import { api } from './client';
import type { ApiMatter, ApiSynthesis, ApiPoolState, ApiPeopleResponse } from './types';
import { transformMatter, transformSynthesis, transformPoolState } from './transforms';
import { pool } from '$lib/state/pool.svelte';

export async function loadPoolData(): Promise<void> {
	pool.loading = true;
	pool.error = null;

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

		// Check if all failed
		const allFailed = [matterResult, synthesisResult, poolStateResult, peopleResult].every(
			(r) => r.status === 'rejected'
		);

		if (allFailed) {
			const firstError =
				matterResult.status === 'rejected' ? matterResult.reason : 'Unknown error';
			pool.error = `Failed to connect to backend: ${firstError.message || firstError}`;
		}
	} catch (e) {
		const message = e instanceof Error ? e.message : 'Unknown error';
		pool.error = `Failed to load pool data: ${message}`;
		console.error('Pool data load error:', e);
	} finally {
		pool.loading = false;
	}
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
