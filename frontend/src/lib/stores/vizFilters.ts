import { writable, derived } from 'svelte/store';
import type { MemoryMatter } from './matter';

export interface VizFilters {
  after?: string;
  before?: string;
  layer?: string;
  minToxicity?: number;
  maxToxicity?: number;
  minNutrient?: number;
  maxNutrient?: number;
  decayState?: string;
  searchPattern?: string;
  selectedMemoryId?: string; // For drill-down views
}

export const vizFilters = writable<VizFilters>({});
export const selectedMemoryId = writable<string | null>(null);

// Derived store that filters memory matter based on viz filters
export const filterMemoryMatter = derived(
  vizFilters,
  ($filters) => (data: MemoryMatter[]): MemoryMatter[] => {
    let filtered = [...data];

    if ($filters.after) {
      filtered = filtered.filter(m => m.timestamp_actual >= $filters.after!);
    }

    if ($filters.before) {
      filtered = filtered.filter(m => m.timestamp_actual <= $filters.before!);
    }

    if ($filters.layer) {
      filtered = filtered.filter(m =>
        m.layers.split('|').includes($filters.layer!)
      );
    }

    if ($filters.minToxicity !== undefined) {
      filtered = filtered.filter(m => m.toxicity >= $filters.minToxicity!);
    }

    if ($filters.maxToxicity !== undefined) {
      filtered = filtered.filter(m => m.toxicity <= $filters.maxToxicity!);
    }

    if ($filters.minNutrient !== undefined) {
      filtered = filtered.filter(m => m.nutrient_density >= $filters.minNutrient!);
    }

    if ($filters.maxNutrient !== undefined) {
      filtered = filtered.filter(m => m.nutrient_density <= $filters.maxNutrient!);
    }

    if ($filters.decayState) {
      filtered = filtered.filter(m => m.decay_state === $filters.decayState);
    }

    if ($filters.searchPattern) {
      const pattern = $filters.searchPattern.toLowerCase();
      filtered = filtered.filter(m =>
        m.raw.toLowerCase().includes(pattern) ||
        m.tags.toLowerCase().includes(pattern)
      );
    }

    return filtered;
  }
);

export function clearVizFilters() {
  vizFilters.set({});
  selectedMemoryId.set(null);
}

export function updateVizFilters(updates: Partial<VizFilters>) {
  vizFilters.update(f => ({ ...f, ...updates }));
}
