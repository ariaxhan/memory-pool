/**
 * Visualization filters store - cross-chart filtering state
 * Enables selection in one visualization to filter all others
 */

import { writable, derived, get } from 'svelte/store';
import type { MemoryMatter } from './matter';
import { parseLayers, parseTags } from '$lib/utils/format';

export interface VisualizationFilters {
  selectedMatterIds: string[];
  dateRange: {
    start: string | null;
    end: string | null;
  };
  selectedTags: string[];
  selectedLayers: string[];
  toxicityRange: [number, number];
  nutrientRange: [number, number];
  decayStates: string[];
  searchText: string;
  showAnomaliesOnly: boolean;
}

const defaultFilters: VisualizationFilters = {
  selectedMatterIds: [],
  dateRange: { start: null, end: null },
  selectedTags: [],
  selectedLayers: [],
  toxicityRange: [0, 5],
  nutrientRange: [0, 5],
  decayStates: [],
  searchText: '',
  showAnomaliesOnly: false
};

export const visualizationFilters = writable<VisualizationFilters>(defaultFilters);

/**
 * Clear all active filters
 */
export function clearFilters(): void {
  visualizationFilters.set(defaultFilters);
}

/**
 * Check if any filters are currently active
 */
export const hasActiveFilters = derived(visualizationFilters, ($filters) => {
  return (
    $filters.selectedMatterIds.length > 0 ||
    $filters.dateRange.start !== null ||
    $filters.dateRange.end !== null ||
    $filters.selectedTags.length > 0 ||
    $filters.selectedLayers.length > 0 ||
    $filters.toxicityRange[0] !== 0 ||
    $filters.toxicityRange[1] !== 5 ||
    $filters.nutrientRange[0] !== 0 ||
    $filters.nutrientRange[1] !== 5 ||
    $filters.decayStates.length > 0 ||
    $filters.searchText !== '' ||
    $filters.showAnomaliesOnly
  );
});

/**
 * Apply filters to matter data
 * @param matter - Array of MemoryMatter to filter
 * @param filters - Active filters
 * @returns Filtered array of MemoryMatter
 */
export function applyMatterFilter(
  matter: MemoryMatter[],
  filters: VisualizationFilters
): MemoryMatter[] {
  let filtered = [...matter];

  // Filter by selected IDs (from selections in visualizations)
  if (filters.selectedMatterIds.length > 0) {
    filtered = filtered.filter(m => filters.selectedMatterIds.includes(m.id));
  }

  // Filter by date range
  if (filters.dateRange.start !== null) {
    filtered = filtered.filter(m => m.timestamp_actual >= filters.dateRange.start!);
  }
  if (filters.dateRange.end !== null) {
    filtered = filtered.filter(m => m.timestamp_actual <= filters.dateRange.end!);
  }

  // Filter by tags
  if (filters.selectedTags.length > 0) {
    filtered = filtered.filter(m => {
      const matterTags = parseTags(m.tags);
      return filters.selectedTags.some(tag => matterTags.includes(tag));
    });
  }

  // Filter by layers
  if (filters.selectedLayers.length > 0) {
    filtered = filtered.filter(m => {
      const matterLayers = parseLayers(m.layers);
      return filters.selectedLayers.some(layer => matterLayers.includes(layer));
    });
  }

  // Filter by toxicity range
  if (filters.toxicityRange[0] !== 0 || filters.toxicityRange[1] !== 5) {
    filtered = filtered.filter(
      m => m.toxicity >= filters.toxicityRange[0] && m.toxicity <= filters.toxicityRange[1]
    );
  }

  // Filter by nutrient density range
  if (filters.nutrientRange[0] !== 0 || filters.nutrientRange[1] !== 5) {
    filtered = filtered.filter(
      m => m.nutrient_density >= filters.nutrientRange[0] && m.nutrient_density <= filters.nutrientRange[1]
    );
  }

  // Filter by decay states
  if (filters.decayStates.length > 0) {
    filtered = filtered.filter(m => filters.decayStates.includes(m.decay_state));
  }

  // Filter by search text (searches in raw field)
  if (filters.searchText !== '') {
    const searchLower = filters.searchText.toLowerCase();
    filtered = filtered.filter(m => m.raw.toLowerCase().includes(searchLower));
  }

  return filtered;
}

/**
 * Get filter summary for display (e.g., "5 filters active")
 */
export const filterSummary = derived(visualizationFilters, ($filters) => {
  const active: string[] = [];

  if ($filters.selectedMatterIds.length > 0) {
    active.push(`${$filters.selectedMatterIds.length} items selected`);
  }

  if ($filters.dateRange.start || $filters.dateRange.end) {
    const start = $filters.dateRange.start
      ? new Date($filters.dateRange.start).toLocaleDateString()
      : 'beginning';
    const end = $filters.dateRange.end
      ? new Date($filters.dateRange.end).toLocaleDateString()
      : 'now';
    active.push(`${start} to ${end}`);
  }

  if ($filters.selectedTags.length > 0) {
    active.push(`Tags: ${$filters.selectedTags.join(', ')}`);
  }

  if ($filters.selectedLayers.length > 0) {
    active.push(`Layers: ${$filters.selectedLayers.join(', ')}`);
  }

  if ($filters.toxicityRange[0] !== 0 || $filters.toxicityRange[1] !== 5) {
    active.push(`Toxicity: ${$filters.toxicityRange[0]}-${$filters.toxicityRange[1]}`);
  }

  if ($filters.nutrientRange[0] !== 0 || $filters.nutrientRange[1] !== 5) {
    active.push(`Nutrient: ${$filters.nutrientRange[0]}-${$filters.nutrientRange[1]}`);
  }

  if ($filters.decayStates.length > 0) {
    active.push(`Decay: ${$filters.decayStates.join(', ')}`);
  }

  if ($filters.searchText !== '') {
    active.push(`Search: "${$filters.searchText}"`);
  }

  if ($filters.showAnomaliesOnly) {
    active.push('Anomalies only');
  }

  return active;
});

/**
 * Helper functions for common filter operations
 */

export function toggleTag(tag: string): void {
  visualizationFilters.update(f => ({
    ...f,
    selectedTags: f.selectedTags.includes(tag)
      ? f.selectedTags.filter(t => t !== tag)
      : [...f.selectedTags, tag]
  }));
}

export function toggleLayer(layer: string): void {
  visualizationFilters.update(f => ({
    ...f,
    selectedLayers: f.selectedLayers.includes(layer)
      ? f.selectedLayers.filter(l => l !== layer)
      : [...f.selectedLayers, layer]
  }));
}

export function toggleDecayState(state: string): void {
  visualizationFilters.update(f => ({
    ...f,
    decayStates: f.decayStates.includes(state)
      ? f.decayStates.filter(s => s !== state)
      : [...f.decayStates, state]
  }));
}

export function setDateRange(start: string | null, end: string | null): void {
  visualizationFilters.update(f => ({
    ...f,
    dateRange: { start, end }
  }));
}

export function setSelectedMatterIds(ids: string[]): void {
  visualizationFilters.update(f => ({
    ...f,
    selectedMatterIds: ids
  }));
}

export function setSearchText(text: string): void {
  visualizationFilters.update(f => ({
    ...f,
    searchText: text
  }));
}

export function setToxicityRange(min: number, max: number): void {
  visualizationFilters.update(f => ({
    ...f,
    toxicityRange: [min, max]
  }));
}

export function setNutrientRange(min: number, max: number): void {
  visualizationFilters.update(f => ({
    ...f,
    nutrientRange: [min, max]
  }));
}

export function toggleAnomaliesOnly(): void {
  visualizationFilters.update(f => ({
    ...f,
    showAnomaliesOnly: !f.showAnomaliesOnly
  }));
}
