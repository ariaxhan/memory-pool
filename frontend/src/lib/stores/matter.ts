/**
 * Memory Matter store - state management for pool contents
 */
import { writable, derived, get } from 'svelte/store';
import { api } from '$lib/api/client';
import { getTextMetrics, type TextMetrics } from '$lib/utils/textAnalysis';

export interface MemoryMatter {
  id: string;
  timestamp_actual: string;
  timestamp_confidence: string;
  source_type: string;
  source_date: string;
  raw: string;
  layers: string;
  tags: string;
  toxicity: number;
  nutrient_density: number;
  decay_state: string;
  name: string;  // LLM-generated evocative name
  pool_reaction: string;
  linked_matter: string;
  textMetrics?: TextMetrics; // Computed text analysis metrics
}

export interface MatterFilters {
  layer?: string;
  tag?: string;
  min_toxicity?: number;
  max_toxicity?: number;
  min_nutrient?: number;
  max_nutrient?: number;
  after?: string;
  before?: string;
  source?: string;
  decay?: string;
  search?: string;
  sort_by?: string;
  sort_order?: 'asc' | 'desc';
  limit?: number;
  [key: string]: string | number | undefined;
}

// Stores
export const matter = writable<MemoryMatter[]>([]);
export const matterLoading = writable(false);
export const matterError = writable<string | null>(null);

export const selectedMatterId = writable<string | null>(null);
export const selectedMatterIds = writable<string[]>([]);

// Derived stores
export const selectedMatter = derived(
  [matter, selectedMatterId],
  ([$matter, $selectedMatterId]) => {
    if (!$selectedMatterId) return null;
    return $matter.find(m => m.id === $selectedMatterId) || null;
  }
);

export const matterById = derived(matter, ($matter) => {
  const map = new Map<string, MemoryMatter>();
  $matter.forEach(m => map.set(m.id, m));
  return map;
});

// Actions
export async function fetchMatter(filters: MatterFilters = {}): Promise<void> {
  matterLoading.set(true);
  matterError.set(null);

  try {
    const data = await api.getMatter(filters);

    // Enrich with text metrics for text-based visualizations
    const enriched = data.map(m => ({
      ...m,
      textMetrics: getTextMetrics(m.raw)
    }));

    matter.set(enriched);
  } catch (error) {
    matterError.set(error instanceof Error ? error.message : 'Failed to fetch matter');
  } finally {
    matterLoading.set(false);
  }
}

export function selectMatter(id: string | null): void {
  selectedMatterId.set(id);
}

export function toggleMatterSelection(id: string): void {
  selectedMatterIds.update(ids => {
    if (ids.includes(id)) {
      return ids.filter(i => i !== id);
    }
    return [...ids, id];
  });
}

export function selectAllMatter(): void {
  selectedMatterIds.set(get(matter).map(m => m.id));
}

export function clearMatterSelection(): void {
  selectedMatterIds.set([]);
}

export async function createMatter(data: Partial<MemoryMatter>): Promise<MemoryMatter> {
  const result = await api.createMatter(data);
  matter.update(items => [...items, result]);
  return result;
}

export async function updateMatter(id: string, updates: Partial<MemoryMatter>): Promise<MemoryMatter> {
  const result = await api.updateMatter(id, updates);
  matter.update(items => items.map(m => m.id === id ? result : m));
  return result;
}

export async function deleteMatter(id: string): Promise<void> {
  await api.deleteMatter(id);
  matter.update(items => items.filter(m => m.id !== id));
  selectedMatterId.update(current => current === id ? null : current);
  selectedMatterIds.update(ids => ids.filter(i => i !== id));
}

export async function importMatter(rows: Record<string, unknown>[]): Promise<{ imported: number; errors: any[] }> {
  // Clean internal flags before sending to API
  const cleanedRows = rows.map(row => {
    const { _invalidTimestamp, ...cleanRow } = row;
    return cleanRow;
  });
  
  const result = await api.importMatter(cleanedRows);
  // Refresh the matter list after import
  await fetchMatter({});
  return result;
}
