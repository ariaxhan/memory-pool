/**
 * Pool state store - health monitoring and observation
 */
import { writable } from 'svelte/store';
import { api } from '$lib/api/client';

export interface PoolState {
  snapshot_date: string | null;
  health: 'thriving' | 'stressed' | 'traumatized' | 'dissociated';
  matter_count: number;
  active_synthesis: string;
  distress_signals: string;
  contamination: string;
}

export interface PoolStats {
  matter_count: number;
  synthesis_count: number;
  avg_toxicity: number;
  avg_nutrient: number;
  layer_distribution: Record<string, number>;
  type_distribution: Record<string, number>;
  decay_distribution: Record<string, number>;
}

export interface PoolInsights {
  health: string;
  patterns: string;
  actions: string;
  generated_at: string;
  error?: string;
}

export interface DistressAnalysis {
  analysis: string;
  raw_signals: string;
  raw_contamination: string;
  generated_at: string;
  error?: string;
}

// Stores
export const poolState = writable<PoolState>({
  snapshot_date: null,
  health: 'dissociated',
  matter_count: 0,
  active_synthesis: '',
  distress_signals: '',
  contamination: ''
});

export const poolStats = writable<PoolStats>({
  matter_count: 0,
  synthesis_count: 0,
  avg_toxicity: 0,
  avg_nutrient: 0,
  layer_distribution: {},
  type_distribution: {},
  decay_distribution: {}
});

export const poolInsights = writable<PoolInsights | null>(null);
export const distressAnalysis = writable<DistressAnalysis | null>(null);

export const poolLoading = writable(false);
export const poolError = writable<string | null>(null);
export const insightsLoading = writable(false);
export const distressLoading = writable(false);

// Actions
export async function fetchPoolState(): Promise<void> {
  poolLoading.set(true);
  poolError.set(null);

  try {
    const data = await api.getPoolState();
    poolState.set(data);
  } catch (error) {
    poolError.set(error instanceof Error ? error.message : 'Failed to fetch pool state');
  } finally {
    poolLoading.set(false);
  }
}

export async function fetchPoolStats(): Promise<void> {
  try {
    const data = await api.getPoolStats();
    poolStats.set(data);
  } catch (error) {
    console.error('Failed to fetch pool stats:', error);
  }
}

export async function fetchPoolHistory(limit?: number): Promise<PoolState[]> {
  try {
    return await api.getPoolHistory(limit);
  } catch (error) {
    console.error('Failed to fetch pool history:', error);
    return [];
  }
}

export async function createPoolSnapshot(): Promise<void> {
  poolLoading.set(true);
  poolError.set(null);

  try {
    // Trigger observation which creates a new snapshot
    const data = await api.getPoolState();
    poolState.set(data);
  } catch (error) {
    poolError.set(error instanceof Error ? error.message : 'Failed to create pool snapshot');
    throw error;
  } finally {
    poolLoading.set(false);
  }
}

export async function fetchPoolInsights(): Promise<void> {
  insightsLoading.set(true);

  try {
    const data = await api.getPoolInsights();
    poolInsights.set(data);
  } catch (error) {
    console.error('Failed to fetch pool insights:', error);
    // Set error state but keep UI functional
    poolInsights.set({
      health: 'Insights unavailable',
      patterns: 'Could not generate insights. Ensure Ollama is running.',
      actions: 'Start Ollama with: ollama serve',
      generated_at: new Date().toISOString(),
      error: error instanceof Error ? error.message : 'Unknown error'
    });
  } finally {
    insightsLoading.set(false);
  }
}

export async function fetchDistressAnalysis(): Promise<void> {
  distressLoading.set(true);

  try {
    const data = await api.getDistressAnalysis();
    distressAnalysis.set(data);
  } catch (error) {
    console.error('Failed to fetch distress analysis:', error);
    // Set error state but keep UI functional
    distressAnalysis.set({
      analysis: 'Analysis unavailable. Could not generate distress analysis. Ensure Ollama is running.',
      raw_signals: 'Error',
      raw_contamination: 'Error',
      generated_at: new Date().toISOString(),
      error: error instanceof Error ? error.message : 'Unknown error'
    });
  } finally {
    distressLoading.set(false);
  }
}

// Health color mapping
export function getHealthColor(health: PoolState['health']): string {
  const colors: Record<PoolState['health'], string> = {
    thriving: 'var(--glow-teal)',
    stressed: 'var(--glow-amber)',
    traumatized: 'var(--glow-coral)',
    dissociated: 'var(--text-ghost)'
  };
  return colors[health] || 'var(--text-muted)';
}

export function getHealthLabel(health: PoolState['health']): string {
  const labels: Record<PoolState['health'], string> = {
    thriving: 'Thriving',
    stressed: 'Stressed',
    traumatized: 'Traumatized',
    dissociated: 'Dissociated'
  };
  return labels[health] || 'Unknown';
}
