/**
 * API client for Synthesis Pool backend
 */

const API_BASE = '/api';

async function request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
  const url = `${API_BASE}${endpoint}`;

  const response = await fetch(url, {
    headers: {
      'Content-Type': 'application/json',
      ...options.headers
    },
    ...options
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: response.statusText }));
    throw new Error(error.detail || `Request failed: ${response.status}`);
  }

  return response.json();
}

export const api = {
  // Generic methods
  async get<T>(endpoint: string): Promise<T> {
    return request(endpoint);
  },

  async post<T>(endpoint: string, data: Record<string, unknown>): Promise<T> {
    return request(endpoint, {
      method: 'POST',
      body: JSON.stringify(data)
    });
  },

  // Health check
  async health(): Promise<{ status: string; pool: string }> {
    return request('/health');
  },

  // Memory Matter
  async getMatter(filters: Record<string, unknown> = {}): Promise<any[]> {
    const params = new URLSearchParams();
    Object.entries(filters).forEach(([key, value]) => {
      if (value !== undefined && value !== null && value !== '') {
        params.append(key, String(value));
      }
    });
    const query = params.toString();
    return request(`/matter${query ? `?${query}` : ''}`);
  },

  async getMatterById(id: string): Promise<any> {
    return request(`/matter/${id}`);
  },

  async createMatter(data: Record<string, unknown>): Promise<any> {
    return request('/matter', {
      method: 'POST',
      body: JSON.stringify(data)
    });
  },

  async updateMatter(id: string, data: Record<string, unknown>): Promise<any> {
    return request(`/matter/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data)
    });
  },

  async deleteMatter(id: string): Promise<void> {
    return request(`/matter/${id}`, { method: 'DELETE' });
  },

  async importMatter(rows: Record<string, unknown>[]): Promise<{ imported: number; errors: any[] }> {
    return request('/matter/import', {
      method: 'POST',
      body: JSON.stringify({ rows })
    });
  },

  // Synthesis
  async getSynthesis(type?: string): Promise<any[]> {
    const query = type ? `?type=${type}` : '';
    return request(`/synthesis${query}`);
  },

  async getSynthesisById(id: string): Promise<any> {
    return request(`/synthesis/${id}`);
  },

  async createSynthesis(data: Record<string, unknown>): Promise<any> {
    return request('/synthesis', {
      method: 'POST',
      body: JSON.stringify(data)
    });
  },

  async deleteSynthesis(id: string): Promise<void> {
    return request(`/synthesis/${id}`, { method: 'DELETE' });
  },

  // Pool State
  async getPoolState(): Promise<any> {
    return request('/pool/state');
  },

  async getPoolHistory(limit?: number): Promise<any[]> {
    const query = limit ? `?limit=${limit}` : '';
    return request(`/pool/history${query}`);
  },

  async getPoolStats(): Promise<any> {
    return request('/pool/stats');
  },

  async getPoolInsights(): Promise<any> {
    return request('/pool/insights');
  },

  async getDistressAnalysis(): Promise<any> {
    return request('/pool/distress-analysis');
  },

  async getInsightsHistory(filters: Record<string, unknown> = {}): Promise<any> {
    const params = new URLSearchParams();
    Object.entries(filters).forEach(([key, value]) => {
      if (value !== undefined && value !== null && value !== '') {
        params.append(key, String(value));
      }
    });
    const query = params.toString();
    return request(`/pool/insights/history${query ? `?${query}` : ''}`);
  },

  // Export
  async exportMatterCSV(): Promise<Blob> {
    const response = await fetch(`${API_BASE}/export/matter.csv`);
    return response.blob();
  },

  async exportMatterJSON(): Promise<any[]> {
    return request('/export/matter.json');
  },

  async exportSynthesisCSV(): Promise<Blob> {
    const response = await fetch(`${API_BASE}/export/synthesis.csv`);
    return response.blob();
  },

  async exportSynthesisJSON(): Promise<any[]> {
    return request('/export/synthesis.json');
  },

  // Predictions
  async trainModels(target: 'pool_health' | 'synthesis_type' | 'all'): Promise<any> {
    return request('/predict/train', {
      method: 'POST',
      body: JSON.stringify({ target })
    });
  },

  async predictHealth(daysBack: number = 7): Promise<any> {
    return request('/predict/predict/health', {
      method: 'POST',
      body: JSON.stringify({ days_back: daysBack })
    });
  },

  async predictSynthesis(matterIds: string[]): Promise<any> {
    return request('/predict/predict/synthesis', {
      method: 'POST',
      body: JSON.stringify({ matter_ids: matterIds })
    });
  },

  async getModelStatus(): Promise<any> {
    return request('/predict/models/status');
  },

  // Advanced Insights
  async analyzeRelationship(person: string): Promise<any> {
    return request(`/insights/relationships/${encodeURIComponent(person)}`);
  },

  async listPeople(): Promise<any> {
    return request('/insights/relationships');
  },

  async analyzeCycles(month?: number): Promise<any> {
    const query = month ? `?month=${month}` : '';
    return request(`/insights/cycles${query}`);
  },

  async analyzeLayerBalance(): Promise<any> {
    return request('/insights/layer-analysis');
  },

  async getHealingPathway(synthesisId: string): Promise<any> {
    return request(`/insights/synthesis/${synthesisId}/healing`);
  },

  // Chat
  async chat(
    messages: { role: string; content: string }[],
    contextFilter?: Record<string, unknown>,
    memoryLimit: number = 20,
    sessionId: string = 'default'
  ): Promise<any> {
    return request('/chat/', {
      method: 'POST',
      body: JSON.stringify({
        messages,
        context_filter: contextFilter,
        memory_limit: memoryLimit,
        session_id: sessionId,
        smart_context: true
      })
    });
  },

  async getGuidedPrompts(): Promise<any> {
    return request('/chat/guided-prompts');
  },

  async runGuidedPrompt(promptKey: string, params: Record<string, string>): Promise<any> {
    return request(`/chat/guided/${promptKey}`, {
      method: 'POST',
      body: JSON.stringify({ params })
    });
  },

  async getChatStatus(): Promise<any> {
    return request('/chat/status');
  },

  async getSlashCommands(): Promise<any> {
    return request('/chat/commands');
  },

  async getSessionFocus(sessionId: string = 'default'): Promise<any> {
    return request(`/chat/focus?session_id=${sessionId}`);
  },

  async setSessionFocus(sessionId: string = 'default', focus: Record<string, unknown>): Promise<any> {
    return request(`/chat/focus?session_id=${sessionId}`, {
      method: 'POST',
      body: JSON.stringify(focus)
    });
  },

  async clearSessionFocus(sessionId: string = 'default'): Promise<any> {
    return request(`/chat/focus?session_id=${sessionId}`, {
      method: 'DELETE'
    });
  },

  async getContextData(): Promise<{
    people: string[];
    layers: string[];
    tags: string[];
    memory_ids: string[];
    synthesis_ids: string[];
  }> {
    return request('/chat/context-data');
  },

  async debugParse(message: string): Promise<any> {
    return request(`/chat/debug-parse?message=${encodeURIComponent(message)}`, {
      method: 'POST'
    });
  },

  // Settings / People Management
  async getPeople(): Promise<{ people: string[]; aliases: Record<string, string> }> {
    return request('/settings/people');
  },

  async getPeopleDetails(): Promise<{
    people: Array<{
      name: string;
      memory_count: number;
      sample_memories: Array<{
        id: string;
        date: string;
        preview: string;
        layers: string;
        toxicity: number;
        nutrient: number;
      }>;
    }>;
  }> {
    return request('/settings/people/details');
  },

  async getPersonMemories(name: string, limit: number = 50): Promise<{
    person: string;
    count: number;
    memories: any[];
  }> {
    return request(`/settings/people/${encodeURIComponent(name)}/memories?limit=${limit}`);
  },

  async addPerson(name: string): Promise<{ message: string; people: string[] }> {
    return request('/settings/people', {
      method: 'POST',
      body: JSON.stringify({ name })
    });
  },

  async removePerson(name: string): Promise<{ message: string; people: string[] }> {
    return request(`/settings/people/${encodeURIComponent(name)}`, {
      method: 'DELETE'
    });
  },

  async addAlias(alias: string, canonical: string): Promise<{ message: string; aliases: Record<string, string> }> {
    return request('/settings/people/alias', {
      method: 'POST',
      body: JSON.stringify({ alias, canonical })
    });
  },

  async removeAlias(alias: string): Promise<{ message: string; aliases: Record<string, string> }> {
    return request(`/settings/people/alias/${encodeURIComponent(alias)}`, {
      method: 'DELETE'
    });
  },

  // Profiles
  async getProfiles(): Promise<{ profiles: Record<string, any> }> {
    return request('/settings/profiles');
  },

  async getPersonProfile(name: string): Promise<{ person: string; profile: any }> {
    return request(`/settings/profiles/${encodeURIComponent(name)}`);
  },

  async generateProfile(name: string): Promise<{ person: string; profile: any; status: string }> {
    return request(`/settings/profiles/${encodeURIComponent(name)}/generate`, {
      method: 'POST'
    });
  },

  // Vision Processing
  async uploadImages(files: File[]): Promise<{ job_id: string; total_images: number; status: string }> {
    const formData = new FormData();
    files.forEach((file) => {
      formData.append('files', file);
    });

    const response = await fetch(`${API_BASE}/vision/process`, {
      method: 'POST',
      body: formData
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: response.statusText }));
      throw new Error(error.detail || `Upload failed: ${response.status}`);
    }

    return response.json();
  },

  async getVisionJobStatus(jobId: string): Promise<any> {
    return request(`/vision/status/${jobId}`);
  },

  async getVisionJobs(): Promise<{ count: number; jobs: any[] }> {
    return request('/vision/jobs');
  },

  async runBatchVisionSynthesis(jobId: string): Promise<any> {
    return request(`/vision/synthesize/${jobId}`, {
      method: 'POST'
    });
  },

  async exportVisionCSV(jobId: string): Promise<Blob> {
    const response = await fetch(`${API_BASE}/vision/export/${jobId}`);
    if (!response.ok) {
      throw new Error('Export failed');
    }
    return response.blob();
  },

  async getVisionCapabilities(): Promise<any> {
    return request('/vision/capabilities');
  },

  async deleteVisionJob(jobId: string): Promise<any> {
    return request(`/vision/jobs/${jobId}`, {
      method: 'DELETE'
    });
  },

  // Spotify Integration
  async getSpotifyStatus(): Promise<{
    connected: boolean;
    configured: boolean;
    processing: boolean;
  }> {
    return request('/spotify/status');
  },

  async setSpotifyCredentials(
    clientId: string,
    clientSecret: string
  ): Promise<{ success: boolean; message: string }> {
    return request('/spotify/credentials', {
      method: 'POST',
      body: JSON.stringify({ client_id: clientId, client_secret: clientSecret })
    });
  },

  async getSpotifyAuthUrl(): Promise<{ url: string }> {
    return request('/spotify/auth/url');
  },

  async disconnectSpotify(): Promise<{ success: boolean }> {
    return request('/spotify/disconnect', { method: 'POST' });
  },

  async startSpotifyProcessing(
    startDate?: string,
    endDate?: string
  ): Promise<{ started: boolean }> {
    return request('/spotify/process', {
      method: 'POST',
      body: JSON.stringify({
        start_date: startDate || null,
        end_date: endDate || null
      })
    });
  },

  async uploadSpotifyJson(
    data: unknown[],
    startDate?: string,
    endDate?: string
  ): Promise<{ started: boolean }> {
    return request('/spotify/process/json', {
      method: 'POST',
      body: JSON.stringify({
        data,
        start_date: startDate || null,
        end_date: endDate || null
      })
    });
  },

  async getSpotifyProgress(): Promise<{
    active: boolean;
    stage: string | null;
    progress: number;
    current_day: string | null;
    results_count: number;
    error: string | null;
  }> {
    return request('/spotify/progress');
  },

  async getSpotifyResults(): Promise<{
    daily_analyses: any[];
    synthesis: any | null;
  }> {
    return request('/spotify/results');
  },

  async cancelSpotifyProcessing(): Promise<{ cancelled: boolean }> {
    return request('/spotify/cancel', { method: 'POST' });
  },

  // Ingest - Raw Text Parsing
  async getIngestStatus(): Promise<{
    available: boolean;
    message: string;
    pool_stats: {
      total_memories: number;
      people_count: number;
      tag_count: number;
    };
  }> {
    return request('/ingest/status');
  },

  async analyzeIngestText(
    rawText: string,
    sourceHint?: string,
    dateHint?: string
  ): Promise<{
    extraction: {
      keywords?: string[];
      people_mentioned?: string[];
      date_hints?: string[];
      layers_detected?: string[];
      emotion_indicators?: string[];
    };
    people_detected: string[];
    context_memories: Array<{
      id: string;
      date: string;
      layers: string;
      preview: string;
      toxicity: number;
      nutrient: number;
      tags: string;
    }>;
    known_people: string[];
  }> {
    return request('/ingest/analyze', {
      method: 'POST',
      body: JSON.stringify({
        raw_text: rawText,
        source_hint: sourceHint,
        date_hint: dateHint
      })
    });
  },

  async parseIngestText(
    rawText: string,
    sourceHint?: string,
    dateHint?: string,
    contextMemoryIds?: string[]
  ): Promise<{
    entries: Array<{
      timestamp_actual: string;
      timestamp_confidence: string;
      source_type: string;
      raw: string;
      layers: string;
      tags: string;
      toxicity: number;
      nutrient_density: number;
      decay_state: string;
      linked_matter: string;
      suggested_pool_reaction: string;
    }>;
    pattern_analysis: {
      reinforcement: string[];
      contradiction: string[];
      evolution: string[];
      new_patterns: string[];
    };
    detected_entities: {
      people: string[];
      dates_mentioned: string[];
      locations: string[];
    };
    context_used: number;
    raw_text_length: number;
    original_raw_text: string;
  }> {
    return request('/ingest/parse', {
      method: 'POST',
      body: JSON.stringify({
        raw_text: rawText,
        source_hint: sourceHint,
        date_hint: dateHint,
        context_memory_ids: contextMemoryIds
      })
    });
  },

  async saveIngestEntries(
    entries: Array<{
      timestamp_actual: string;
      timestamp_confidence: string;
      source_type: string;
      raw: string;
      layers: string;
      tags: string;
      toxicity: number;
      nutrient_density: number;
      decay_state: string;
      pool_reaction?: string;
      linked_matter?: string;
    }>
  ): Promise<{
    success: boolean;
    saved_count: number;
    saved_ids: string[];
    errors: Array<{ index: number; error: string }>;
  }> {
    return request('/ingest/save', {
      method: 'POST',
      body: JSON.stringify({ entries })
    });
  }
};
