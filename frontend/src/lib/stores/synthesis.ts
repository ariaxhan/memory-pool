/**
 * Synthesis store - state management for harvested outputs
 */
import { writable, derived } from 'svelte/store';
import { api } from '$lib/api/client';

export interface SynthesisOutput {
  id: string;
  type: string;
  derived_from: string;
  concentration: number;
  label: string;
  description: string;
  application: string;
  harvest_date: string;
}

export interface SynthesisCreate {
  type: string;
  derived_from: string;
  concentration: number;
  label: string;
  description: string;
  application: string;
  [key: string]: string | number;
}

// Stores
export const synthesis = writable<SynthesisOutput[]>([]);
export const synthesisLoading = writable(false);
export const synthesisError = writable<string | null>(null);

// Derived stores
export const synthesisByType = derived(synthesis, ($synthesis) => {
  const grouped: Record<string, SynthesisOutput[]> = {};
  $synthesis.forEach(s => {
    if (!grouped[s.type]) grouped[s.type] = [];
    grouped[s.type].push(s);
  });
  return grouped;
});

export const synthesisById = derived(synthesis, ($synthesis) => {
  const map = new Map<string, SynthesisOutput>();
  $synthesis.forEach(s => map.set(s.id, s));
  return map;
});

// Actions
export async function fetchSynthesis(type?: string | null): Promise<void> {
  synthesisLoading.set(true);
  synthesisError.set(null);

  try {
    const data = await api.getSynthesis(type || undefined);
    synthesis.set(data);
  } catch (error) {
    synthesisError.set(error instanceof Error ? error.message : 'Failed to fetch synthesis');
  } finally {
    synthesisLoading.set(false);
  }
}

export async function createSynthesis(data: SynthesisCreate): Promise<SynthesisOutput> {
  const result = await api.createSynthesis(data);
  synthesis.update(items => [...items, result]);
  return result;
}

export async function deleteSynthesis(id: string): Promise<void> {
  await api.deleteSynthesis(id);
  synthesis.update(items => items.filter(s => s.id !== id));
}

// Get synthesis outputs derived from a specific matter
export function getSynthesisForMatter(matterId: string, allSynthesis: SynthesisOutput[]): SynthesisOutput[] {
  return allSynthesis.filter(s => {
    const derivedFrom = s.derived_from.split(',').map(id => id.trim());
    return derivedFrom.includes(matterId);
  });
}
