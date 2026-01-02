/**
 * Oracle store - manages state for 7 analysis modes
 *
 * Modes:
 * 1. Pattern Interrogator - Find contradictions in patterns
 * 2. Temporal Anomaly Hunter - Investigate gaps
 * 3. Entity Trajectory Mapper - Trace relationships
 * 4. Compression Point Archaeology - Excavate wounds
 * 5. Nutrient Extraction Maximizer - Extract insights
 * 6. Synthesis Reactor - Combine syntheses
 * 7. Behavioral Oracle - Predict behavior
 */
import { writable, derived } from 'svelte/store';
import { api } from '$lib/api/client';

// Types
export type OracleMode =
  | 'pattern'
  | 'temporal'
  | 'entity'
  | 'compression'
  | 'nutrient'
  | 'synthesis'
  | 'behavioral';

export interface OracleModeConfig {
  id: OracleMode;
  label: string;
  description: string;
  icon: string;
  color: string;
}

export interface PatternStat {
  tag: string;
  count: number;
  people: string[];
}

export interface TemporalGap {
  year: number;
  month: number;
  count: number;
  before_toxicity: number | null;
  after_toxicity: number | null;
}

export interface MonthlyHeatmap {
  year: number;
  month: number;
  count: number;
  avg_toxicity: number | null;
  avg_nutrient: number | null;
}

export interface PersonTrajectory {
  name: string;
  memory_count: number;
  date_range?: [string, string];
  avg_toxicity?: number;
  sample_memories?: Array<{
    id: string;
    date: string;
    preview: string;
    layers: string;
    toxicity: number;
    nutrient: number;
  }>;
}

export interface ToxicityCluster {
  period: string;
  count: number;
  patterns: string[];
}

export interface NutrientCompressed {
  id: string;
  preview: string;
  nutrient: number;
  toxicity: number;
  layers: string;
  date: string;
}

export interface OracleStats {
  patterns: PatternStat[];
  temporal_gaps: TemporalGap[];
  monthly_heatmap: MonthlyHeatmap[];
  people: PersonTrajectory[];
  high_toxicity_clusters: ToxicityCluster[];
  nutrient_compressed: NutrientCompressed[];
}

export interface OracleResponse {
  mode: string;
  analysis: string;
  generated_at: string;
  entries?: unknown[];
  [key: string]: unknown;
}

// Mode configurations
export const ORACLE_MODES: OracleModeConfig[] = [
  {
    id: 'temporal',
    label: 'Temporal Anomaly',
    description: 'Investigate gaps and blank periods',
    icon: 'CAL',
    color: 'var(--glow-coral)'
  },
  {
    id: 'pattern',
    label: 'Pattern Interrogator',
    description: 'Find contradictions in patterns',
    icon: 'PTN',
    color: 'var(--glow-violet)'
  },
  {
    id: 'entity',
    label: 'Entity Trajectory',
    description: 'Trace relationship arcs',
    icon: 'ENT',
    color: 'var(--glow-cyan)'
  },
  {
    id: 'compression',
    label: 'Compression Point',
    description: 'Excavate wound origins',
    icon: 'CMP',
    color: 'var(--glow-coral)'
  },
  {
    id: 'nutrient',
    label: 'Nutrient Extraction',
    description: 'Expand high-insight entries',
    icon: 'NUT',
    color: 'var(--glow-teal)'
  },
  {
    id: 'synthesis',
    label: 'Synthesis Reactor',
    description: 'Combine syntheses for new insights',
    icon: 'SYN',
    color: 'var(--glow-amber)'
  },
  {
    id: 'behavioral',
    label: 'Behavioral Oracle',
    description: 'Predict future behavior',
    icon: 'BEH',
    color: 'var(--glow-blue)'
  }
];

// Stores
export const activeMode = writable<OracleMode>('temporal');
export const oracleStats = writable<OracleStats | null>(null);
export const oracleStatsLoading = writable(false);
export const oracleStatsError = writable<string | null>(null);

export const oracleResponse = writable<OracleResponse | null>(null);
export const oracleLoading = writable(false);
export const oracleError = writable<string | null>(null);

export const oracleAvailable = writable(false);

// Response cache by mode
const responseCache = writable<Map<string, OracleResponse>>(new Map());

// Derived stores
export const currentModeConfig = derived(activeMode, ($mode) =>
  ORACLE_MODES.find((m) => m.id === $mode) || ORACLE_MODES[0]
);

export const sortedPatterns = derived(oracleStats, ($stats) =>
  $stats?.patterns.sort((a, b) => b.count - a.count) || []
);

export const sortedPeople = derived(oracleStats, ($stats) =>
  $stats?.people.sort((a, b) => b.memory_count - a.memory_count) || []
);

export const recentGaps = derived(oracleStats, ($stats) =>
  $stats?.temporal_gaps.slice(0, 20) || []
);

// Actions
export async function checkOracleStatus(): Promise<boolean> {
  try {
    const status = await api.getOracleStatus();
    oracleAvailable.set(status.available);
    return status.available;
  } catch {
    oracleAvailable.set(false);
    return false;
  }
}

export async function fetchOracleStats(): Promise<void> {
  oracleStatsLoading.set(true);
  oracleStatsError.set(null);

  try {
    const stats = await api.getOracleStats();
    oracleStats.set(stats);
  } catch (error) {
    oracleStatsError.set(error instanceof Error ? error.message : 'Failed to load stats');
  } finally {
    oracleStatsLoading.set(false);
  }
}

export async function runPatternAnalysis(
  patternTag: string,
  comparePeople?: boolean
): Promise<void> {
  oracleLoading.set(true);
  oracleError.set(null);

  try {
    const response = await api.oraclePattern(patternTag, comparePeople);
    oracleResponse.set(response);
    cacheResponse('pattern', patternTag, response);
  } catch (error) {
    oracleError.set(error instanceof Error ? error.message : 'Analysis failed');
  } finally {
    oracleLoading.set(false);
  }
}

export async function runTemporalAnalysis(year: number, month: number): Promise<void> {
  oracleLoading.set(true);
  oracleError.set(null);

  try {
    const response = await api.oracleTemporal(year, month);
    oracleResponse.set(response);
    cacheResponse('temporal', `${year}-${month}`, response);
  } catch (error) {
    oracleError.set(error instanceof Error ? error.message : 'Analysis failed');
  } finally {
    oracleLoading.set(false);
  }
}

export async function runEntityAnalysis(person: string): Promise<void> {
  oracleLoading.set(true);
  oracleError.set(null);

  try {
    const response = await api.oracleEntity(person);
    oracleResponse.set(response);
    cacheResponse('entity', person, response);
  } catch (error) {
    oracleError.set(error instanceof Error ? error.message : 'Analysis failed');
  } finally {
    oracleLoading.set(false);
  }
}

export async function runCompressionAnalysis(
  patternTag?: string,
  minToxicity?: number
): Promise<void> {
  oracleLoading.set(true);
  oracleError.set(null);

  try {
    const response = await api.oracleCompression(patternTag, minToxicity);
    oracleResponse.set(response);
    cacheResponse('compression', patternTag || 'all', response);
  } catch (error) {
    oracleError.set(error instanceof Error ? error.message : 'Analysis failed');
  } finally {
    oracleLoading.set(false);
  }
}

export async function runNutrientAnalysis(memoryId: string): Promise<void> {
  oracleLoading.set(true);
  oracleError.set(null);

  try {
    const response = await api.oracleNutrient(memoryId);
    oracleResponse.set(response);
    cacheResponse('nutrient', memoryId, response);
  } catch (error) {
    oracleError.set(error instanceof Error ? error.message : 'Analysis failed');
  } finally {
    oracleLoading.set(false);
  }
}

export async function runSynthesisAnalysis(
  synthesisId1: string,
  synthesisId2: string
): Promise<void> {
  oracleLoading.set(true);
  oracleError.set(null);

  try {
    const response = await api.oracleSynthesis(synthesisId1, synthesisId2);
    oracleResponse.set(response);
    cacheResponse('synthesis', `${synthesisId1}-${synthesisId2}`, response);
  } catch (error) {
    oracleError.set(error instanceof Error ? error.message : 'Analysis failed');
  } finally {
    oracleLoading.set(false);
  }
}

export async function runBehavioralAnalysis(decisionKeyword?: string): Promise<void> {
  oracleLoading.set(true);
  oracleError.set(null);

  try {
    const response = await api.oracleBehavioral(decisionKeyword);
    oracleResponse.set(response);
    cacheResponse('behavioral', decisionKeyword || 'general', response);
  } catch (error) {
    oracleError.set(error instanceof Error ? error.message : 'Analysis failed');
  } finally {
    oracleLoading.set(false);
  }
}

function cacheResponse(mode: string, key: string, response: OracleResponse): void {
  responseCache.update((cache) => {
    cache.set(`${mode}:${key}`, response);
    return cache;
  });
}

export function getCachedResponse(mode: string, key: string): OracleResponse | undefined {
  let cached: OracleResponse | undefined;
  responseCache.subscribe((cache) => {
    cached = cache.get(`${mode}:${key}`);
  })();
  return cached;
}

export function clearOracleResponse(): void {
  oracleResponse.set(null);
  oracleError.set(null);
}

export function setActiveMode(mode: OracleMode): void {
  activeMode.set(mode);
  clearOracleResponse();
}
