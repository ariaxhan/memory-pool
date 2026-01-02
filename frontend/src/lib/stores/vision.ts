/**
 * Vision store - state management for image processing.
 */

import { writable, derived, get } from 'svelte/store';
import { api } from '$lib/api/client';

export interface ImageResult {
  filename: string;
  timestamp_actual: string;
  timestamp_confidence: string;
  description: string;
  tags: string;
  layers: string;
  toxicity: number;
  nutrient_density: number;
  decay_state: string;
  synthesis: string;
  stored_path: string;
  people_count: number;
}

export interface VisionJob {
  id: string;
  status: 'pending' | 'processing' | 'complete' | 'error' | 'deleted';
  total_images: number;
  processed: number;
  current_image: string | null;
  results: ImageResult[];
  errors: Array<{ filename: string; error: string }>;
  batch_synthesis: BatchSynthesis | null;
  created_at: string;
  completed_at: string | null;
}

export interface BatchSynthesis {
  temporal_analysis: string;
  attention_map: string;
  social_analysis: string;
  emotional_arc: string;
  synthesis_report: string;
  generated_at: string;
  image_count: number;
  date_range: string | null;
  tag_frequency: Record<string, number>;
  solo_ratio: number;
}

export interface VisionCapabilities {
  vision_model_available: boolean;
  vision_model: string;
  pil_available: boolean;
  heif_available: boolean;
  supported_extensions: string[];
  images_dir: string;
  max_recommended_size: number;
  ready: boolean;
}

// Core stores
export const currentJob = writable<VisionJob | null>(null);
export const allJobs = writable<VisionJob[]>([]);
export const visionLoading = writable(false);
export const visionError = writable<string | null>(null);
export const capabilities = writable<VisionCapabilities | null>(null);

// Polling interval reference
let pollInterval: ReturnType<typeof setInterval> | null = null;

// Derived stores
export const jobProgress = derived(currentJob, ($job) => {
  if (!$job) return 0;
  if ($job.total_images === 0) return 0;
  return Math.round(($job.processed / $job.total_images) * 100);
});

export const isProcessing = derived(currentJob, ($job) => {
  return $job?.status === 'pending' || $job?.status === 'processing';
});

export const isComplete = derived(currentJob, ($job) => {
  return $job?.status === 'complete';
});

export const hasSynthesis = derived(currentJob, ($job) => {
  return $job?.batch_synthesis !== null;
});

// Actions
export async function fetchCapabilities(): Promise<void> {
  try {
    const data = await api.getVisionCapabilities();
    capabilities.set(data);
  } catch (e) {
    visionError.set(e instanceof Error ? e.message : 'Failed to fetch capabilities');
  }
}

export async function uploadImages(files: File[]): Promise<string | null> {
  visionLoading.set(true);
  visionError.set(null);

  try {
    const result = await api.uploadImages(files);
    const jobId = result.job_id;

    // Start polling for status
    startPolling(jobId);

    return jobId;
  } catch (e) {
    visionError.set(e instanceof Error ? e.message : 'Upload failed');
    return null;
  } finally {
    visionLoading.set(false);
  }
}

export async function fetchJobStatus(jobId: string): Promise<void> {
  try {
    const status = await api.getVisionJobStatus(jobId);
    currentJob.set(status);

    // Stop polling if complete or error
    if (status.status === 'complete' || status.status === 'error') {
      stopPolling();
    }
  } catch (e) {
    visionError.set(e instanceof Error ? e.message : 'Failed to fetch status');
    stopPolling();
  }
}

export function startPolling(jobId: string, intervalMs: number = 2000): void {
  stopPolling(); // Clear any existing interval

  // Fetch immediately
  fetchJobStatus(jobId);

  // Then poll
  pollInterval = setInterval(() => {
    fetchJobStatus(jobId);
  }, intervalMs);
}

export function stopPolling(): void {
  if (pollInterval) {
    clearInterval(pollInterval);
    pollInterval = null;
  }
}

export async function runBatchSynthesis(jobId: string): Promise<void> {
  visionLoading.set(true);
  visionError.set(null);

  try {
    const result = await api.runBatchVisionSynthesis(jobId);

    // Update current job with synthesis
    const job = get(currentJob);
    if (job && job.id === jobId) {
      currentJob.set({
        ...job,
        batch_synthesis: result.synthesis
      });
    }
  } catch (e) {
    visionError.set(e instanceof Error ? e.message : 'Synthesis failed');
  } finally {
    visionLoading.set(false);
  }
}

export async function exportCSV(jobId: string): Promise<void> {
  try {
    const blob = await api.exportVisionCSV(jobId);

    // Create download link
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `vision_export_${jobId}.csv`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  } catch (e) {
    visionError.set(e instanceof Error ? e.message : 'Export failed');
  }
}

export interface SaveResult {
  success: boolean;
  savedCount: number;
  savedIds: string[];
  errors: Array<{ index: number; filename: string; error: string }>;
}

export async function saveToPool(jobId: string): Promise<SaveResult | null> {
  visionLoading.set(true);
  visionError.set(null);

  try {
    const result = await api.saveVisionToPool(jobId);
    return {
      success: result.success,
      savedCount: result.saved_count,
      savedIds: result.saved_ids,
      errors: result.errors
    };
  } catch (e) {
    visionError.set(e instanceof Error ? e.message : 'Save to pool failed');
    return null;
  } finally {
    visionLoading.set(false);
  }
}

export async function fetchAllJobs(): Promise<void> {
  try {
    const result = await api.getVisionJobs();
    allJobs.set(result.jobs);
  } catch (e) {
    visionError.set(e instanceof Error ? e.message : 'Failed to fetch jobs');
  }
}

export function resetVision(): void {
  stopPolling();
  currentJob.set(null);
  visionError.set(null);
  visionLoading.set(false);
}
