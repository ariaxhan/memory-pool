/**
 * Spotify integration store for state management.
 */

import { writable, derived } from 'svelte/store';
import { api } from '$lib/api/client';

// Types

export interface DailyMetrics {
  date: string;
  track_count: number;
  total_minutes: number;
  avg_valence: number | null;
  avg_energy: number | null;
  valence_variance: number | null;
  top_artist: string;
  top_track: string;
  repeat_count: number;
  unique_artists: number;
  unique_tracks: number;
}

export interface DailyAnalysis {
  date: string;
  emotional_state: string;
  regulation_pattern: 'spiral' | 'shift' | 'stable' | 'chaotic';
  toxicity: number;
  nutrient_density: number;
  tags: string[];
  synthesis: string;
  raw_metrics: DailyMetrics;
}

export interface TemporalSynthesisReport {
  date_range: string;
  days_analyzed: number;
  dominant_pattern: string;
  avg_toxicity: number;
  avg_nutrient: number;
  crisis_periods: string[];
  comfort_artists: string[];
  full_report: string;
}

// Connection state
export const spotifyConfigured = writable(false);
export const spotifyConnected = writable(false);
export const spotifyLoading = writable(false);
export const spotifyError = writable<string | null>(null);

// Processing state
export const processingActive = writable(false);
export const processingStage = writable<string | null>(null);
export const processingProgress = writable(0);
export const processingCurrentDay = writable<string | null>(null);
export const processingError = writable<string | null>(null);

// Results
export const dailyAnalyses = writable<DailyAnalysis[]>([]);
export const temporalSynthesis = writable<TemporalSynthesisReport | null>(null);

// Derived stores
export const hasResults = derived(dailyAnalyses, ($analyses) => $analyses.length > 0);
export const analysisCount = derived(dailyAnalyses, ($analyses) => $analyses.length);

export const crisisDays = derived(dailyAnalyses, ($analyses) =>
  $analyses.filter((a) => a.toxicity >= 4)
);

export const patternCounts = derived(dailyAnalyses, ($analyses) => {
  const counts = { spiral: 0, shift: 0, stable: 0, chaotic: 0 };
  $analyses.forEach((a) => {
    if (a.regulation_pattern in counts) {
      counts[a.regulation_pattern as keyof typeof counts]++;
    }
  });
  return counts;
});

// Actions

export async function checkSpotifyStatus(): Promise<void> {
  spotifyLoading.set(true);
  spotifyError.set(null);

  try {
    const status = await api.getSpotifyStatus();
    spotifyConfigured.set(status.configured);
    spotifyConnected.set(status.connected);
    processingActive.set(status.processing);
  } catch (error) {
    spotifyError.set(error instanceof Error ? error.message : 'Failed to check status');
  } finally {
    spotifyLoading.set(false);
  }
}

export async function saveCredentials(clientId: string, clientSecret: string): Promise<boolean> {
  spotifyLoading.set(true);
  spotifyError.set(null);

  try {
    await api.setSpotifyCredentials(clientId, clientSecret);
    spotifyConfigured.set(true);
    return true;
  } catch (error) {
    spotifyError.set(error instanceof Error ? error.message : 'Failed to save credentials');
    return false;
  } finally {
    spotifyLoading.set(false);
  }
}

export async function connectSpotify(): Promise<void> {
  spotifyError.set(null);

  try {
    const { url } = await api.getSpotifyAuthUrl();
    // Redirect to Spotify OAuth
    window.location.href = url;
  } catch (error) {
    spotifyError.set(error instanceof Error ? error.message : 'Failed to get auth URL');
  }
}

export async function disconnectSpotify(): Promise<void> {
  spotifyLoading.set(true);
  spotifyError.set(null);

  try {
    await api.disconnectSpotify();
    spotifyConnected.set(false);
    // Clear results
    dailyAnalyses.set([]);
    temporalSynthesis.set(null);
  } catch (error) {
    spotifyError.set(error instanceof Error ? error.message : 'Failed to disconnect');
  } finally {
    spotifyLoading.set(false);
  }
}

export async function startProcessing(
  startDate?: string,
  endDate?: string
): Promise<boolean> {
  processingError.set(null);
  dailyAnalyses.set([]);
  temporalSynthesis.set(null);

  try {
    await api.startSpotifyProcessing(startDate, endDate);
    processingActive.set(true);
    startPolling();
    return true;
  } catch (error) {
    processingError.set(error instanceof Error ? error.message : 'Failed to start processing');
    return false;
  }
}

export async function uploadJsonHistory(
  data: unknown[],
  startDate?: string,
  endDate?: string
): Promise<boolean> {
  processingError.set(null);
  dailyAnalyses.set([]);
  temporalSynthesis.set(null);

  try {
    await api.uploadSpotifyJson(data, startDate, endDate);
    processingActive.set(true);
    startPolling();
    return true;
  } catch (error) {
    processingError.set(error instanceof Error ? error.message : 'Failed to upload JSON');
    return false;
  }
}

export async function cancelProcessing(): Promise<void> {
  try {
    await api.cancelSpotifyProcessing();
    processingActive.set(false);
    stopPolling();
  } catch (error) {
    processingError.set(error instanceof Error ? error.message : 'Failed to cancel');
  }
}

// Polling for progress
let pollInterval: ReturnType<typeof setInterval> | null = null;

function startPolling(): void {
  if (pollInterval) clearInterval(pollInterval);

  pollInterval = setInterval(async () => {
    try {
      const progress = await api.getSpotifyProgress();

      processingStage.set(progress.stage);
      processingProgress.set(progress.progress);
      processingCurrentDay.set(progress.current_day);

      if (progress.error) {
        processingError.set(progress.error);
        processingActive.set(false);
        stopPolling();
        return;
      }

      if (!progress.active) {
        processingActive.set(false);
        stopPolling();
        // Fetch final results
        await fetchResults();
      }
    } catch (error) {
      processingError.set(error instanceof Error ? error.message : 'Polling failed');
      stopPolling();
    }
  }, 1000);
}

function stopPolling(): void {
  if (pollInterval) {
    clearInterval(pollInterval);
    pollInterval = null;
  }
}

async function fetchResults(): Promise<void> {
  try {
    const results = await api.getSpotifyResults();
    dailyAnalyses.set(results.daily_analyses || []);
    temporalSynthesis.set(results.synthesis || null);
  } catch (error) {
    processingError.set(error instanceof Error ? error.message : 'Failed to fetch results');
  }
}

// Handle OAuth callback success/error from URL params
export function handleOAuthCallback(): { success: boolean; error?: string } {
  if (typeof window === 'undefined') return { success: false };

  const params = new URLSearchParams(window.location.search);
  const success = params.get('success');
  const error = params.get('error');

  if (success === 'true') {
    spotifyConnected.set(true);
    // Clean URL
    window.history.replaceState({}, '', window.location.pathname);
    return { success: true };
  }

  if (error) {
    spotifyError.set(decodeURIComponent(error));
    // Clean URL
    window.history.replaceState({}, '', window.location.pathname);
    return { success: false, error: decodeURIComponent(error) };
  }

  return { success: false };
}

// Export results to CSV format
export function exportToCSV(): string {
  let analyses: DailyAnalysis[] = [];
  dailyAnalyses.subscribe((value) => (analyses = value))();

  if (analyses.length === 0) return '';

  const headers = [
    'date',
    'emotional_state',
    'regulation_pattern',
    'toxicity',
    'nutrient_density',
    'tags',
    'synthesis',
    'track_count',
    'total_minutes',
    'top_artist',
    'top_track',
    'repeat_count',
    'avg_valence',
    'avg_energy'
  ];

  const rows = analyses.map((a) => [
    a.date,
    `"${a.emotional_state.replace(/"/g, '""')}"`,
    a.regulation_pattern,
    a.toxicity,
    a.nutrient_density,
    `"${a.tags.join(', ')}"`,
    `"${a.synthesis.replace(/"/g, '""')}"`,
    a.raw_metrics.track_count,
    a.raw_metrics.total_minutes.toFixed(1),
    `"${a.raw_metrics.top_artist}"`,
    `"${a.raw_metrics.top_track}"`,
    a.raw_metrics.repeat_count,
    a.raw_metrics.avg_valence?.toFixed(3) || '',
    a.raw_metrics.avg_energy?.toFixed(3) || ''
  ]);

  return [headers.join(','), ...rows.map((r) => r.join(','))].join('\n');
}
