/**
 * API client for Synthesis Pool backend
 */

// Use environment variable or fallback to Workers URL
const API_BASE = import.meta.env.PUBLIC_API_URL || 'https://memory-pool-api.ariaxhan.workers.dev/api';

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

  // Semantic Search
  async semanticSearch(
    query: string,
    options: {
      limit?: number;
      layer?: string;
      minToxicity?: number;
      maxToxicity?: number;
      minNutrient?: number;
      maxNutrient?: number;
      dateStart?: string;
      dateEnd?: string;
    } = {}
  ): Promise<{ query: string; count: number; results: any[] }> {
    return request('/matter/search/semantic', {
      method: 'POST',
      body: JSON.stringify({
        query,
        limit: options.limit || 10,
        layer: options.layer,
        min_toxicity: options.minToxicity,
        max_toxicity: options.maxToxicity,
        min_nutrient: options.minNutrient,
        max_nutrient: options.maxNutrient,
        date_start: options.dateStart,
        date_end: options.dateEnd
      })
    });
  },

  async hybridSearch(
    query: string,
    options: {
      limit?: number;
      semanticWeight?: number;
      layer?: string;
      minToxicity?: number;
      maxToxicity?: number;
      minNutrient?: number;
      dateStart?: string;
      dateEnd?: string;
    } = {}
  ): Promise<{ query: string; semantic_weight: number; count: number; results: any[] }> {
    return request('/matter/search/hybrid', {
      method: 'POST',
      body: JSON.stringify({
        query,
        limit: options.limit || 10,
        semantic_weight: options.semanticWeight || 0.7,
        layer: options.layer,
        min_toxicity: options.minToxicity,
        max_toxicity: options.maxToxicity,
        min_nutrient: options.minNutrient,
        date_start: options.dateStart,
        date_end: options.dateEnd
      })
    });
  },

  async findSimilar(
    matterId: string,
    limit: number = 5
  ): Promise<{ source_id: string; count: number; similar: any[] }> {
    return request(`/matter/${matterId}/similar?limit=${limit}`);
  },

  // Embeddings Management
  async getEmbeddingStatus(): Promise<{
    initialized: boolean;
    indexed_count: number;
    csv_count: number;
    in_sync: boolean;
    rebuild_in_progress?: boolean;
    rebuild_progress?: { current: number; total: number };
    last_rebuild?: { success: boolean; indexed: number; total: number; errors: number };
    error?: string;
  }> {
    return request('/embeddings/status');
  },

  async rebuildEmbeddings(): Promise<{ started: boolean; message: string }> {
    return request('/embeddings/rebuild', { method: 'POST' });
  },

  async getRebuildProgress(): Promise<{
    in_progress: boolean;
    progress: number;
    total: number;
    error: string | null;
    last_result: { success: boolean; indexed?: number; total?: number; errors?: number; error?: string } | null;
  }> {
    return request('/embeddings/rebuild/progress');
  },

  async initializeEmbeddings(): Promise<{
    initialized: boolean;
    indexed_count?: number;
    csv_count?: number;
    in_sync?: boolean;
    error?: string;
  }> {
    return request('/embeddings/initialize', { method: 'POST' });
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

  async saveVisionToPool(jobId: string): Promise<{
    success: boolean;
    saved_count: number;
    saved_ids: string[];
    errors: Array<{ index: number; filename: string; error: string }>;
    job_id: string;
  }> {
    return request(`/vision/save/${jobId}`, {
      method: 'POST'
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
  },

  // Oracle - 7 Analysis Modes
  async getOracleStats(): Promise<{
    patterns: Array<{ tag: string; count: number; people: string[] }>;
    temporal_gaps: Array<{
      year: number;
      month: number;
      count: number;
      before_toxicity: number | null;
      after_toxicity: number | null;
    }>;
    monthly_heatmap: Array<{
      year: number;
      month: number;
      count: number;
      avg_toxicity: number | null;
      avg_nutrient: number | null;
    }>;
    people: Array<{
      name: string;
      memory_count: number;
      date_range?: [string, string];
      avg_toxicity?: number;
    }>;
    high_toxicity_clusters: Array<{ period: string; count: number; patterns: string[] }>;
    nutrient_compressed: Array<{
      id: string;
      preview: string;
      nutrient: number;
      toxicity: number;
      layers: string;
      date: string;
    }>;
  }> {
    return request('/oracle/stats');
  },

  async getOracleStatus(): Promise<{ available: boolean; message: string }> {
    return request('/oracle/status');
  },

  async oraclePattern(
    patternTag: string,
    comparePeople?: boolean
  ): Promise<{
    mode: string;
    pattern_tag: string;
    entry_count: number;
    entries: any[];
    analysis: string;
    generated_at: string;
  }> {
    return request('/oracle/pattern', {
      method: 'POST',
      body: JSON.stringify({
        pattern_tag: patternTag,
        compare_people: comparePeople || false
      })
    });
  },

  async oracleTemporal(
    year: number,
    month: number
  ): Promise<{
    mode: string;
    year: number;
    month: number;
    gap_info: {
      year: number;
      month: number;
      count: number;
      before_toxicity: number | null;
      after_toxicity: number | null;
    };
    before_entries: any[];
    after_entries: any[];
    analysis: string;
    generated_at: string;
  }> {
    return request('/oracle/temporal', {
      method: 'POST',
      body: JSON.stringify({ year, month })
    });
  },

  async oracleEntity(
    person: string
  ): Promise<{
    mode: string;
    person: string;
    entry_count: number;
    date_range: [string | null, string | null];
    avg_toxicity: number;
    avg_nutrient: number;
    entries: any[];
    analysis: string;
    generated_at: string;
  }> {
    return request('/oracle/entity', {
      method: 'POST',
      body: JSON.stringify({ person })
    });
  },

  async oracleCompression(
    patternTag?: string,
    minToxicity?: number
  ): Promise<{
    mode: string;
    pattern_tag: string | null;
    min_toxicity: number;
    entry_count: number;
    origin_entry: any | null;
    entries: any[];
    analysis: string;
    generated_at: string;
  }> {
    return request('/oracle/compression', {
      method: 'POST',
      body: JSON.stringify({
        pattern_tag: patternTag || null,
        min_toxicity: minToxicity || 4
      })
    });
  },

  async oracleNutrient(
    memoryId: string
  ): Promise<{
    mode: string;
    memory_id: string;
    entry: any;
    related_entries: any[];
    analysis: string;
    generated_at: string;
  }> {
    return request('/oracle/nutrient', {
      method: 'POST',
      body: JSON.stringify({ memory_id: memoryId })
    });
  },

  async oracleSynthesis(
    synthesisId1: string,
    synthesisId2: string
  ): Promise<{
    mode: string;
    synthesis_1: any;
    synthesis_2: any;
    common_memories: any[];
    analysis: string;
    generated_at: string;
  }> {
    return request('/oracle/synthesis', {
      method: 'POST',
      body: JSON.stringify({
        synthesis_id_1: synthesisId1,
        synthesis_id_2: synthesisId2
      })
    });
  },

  async oracleBehavioral(
    decisionKeyword?: string
  ): Promise<{
    mode: string;
    decision_keyword: string | null;
    decision_entries: any[];
    outcome_entries: any[];
    analysis: string;
    generated_at: string;
  }> {
    return request('/oracle/behavioral', {
      method: 'POST',
      body: JSON.stringify({
        decision_keyword: decisionKeyword || null
      })
    });
  },

  // User Configuration
  async getConfig(): Promise<{
    user_name: string;
    relationship_names: string[];
    setup_complete: boolean;
    theme: string;
  }> {
    return request('/config/');
  },

  async updateConfig(config: {
    user_name?: string;
    relationship_names?: string[];
  }): Promise<{
    user_name: string;
    relationship_names: string[];
    setup_complete: boolean;
    theme: string;
  }> {
    return request('/config/', {
      method: 'PUT',
      body: JSON.stringify(config)
    });
  },

  async getUserName(): Promise<{ user_name: string }> {
    return request('/config/user-name');
  },

  async setUserName(name: string): Promise<{ user_name: string; success: boolean }> {
    return request('/config/user-name', {
      method: 'PUT',
      body: JSON.stringify({ name })
    });
  },

  async getSetupStatus(): Promise<{ setup_complete: boolean }> {
    return request('/config/setup-status');
  },

  async completeSetup(): Promise<{ setup_complete: boolean; success: boolean }> {
    return request('/config/setup-complete', { method: 'POST' });
  },

  // Intelligence - Sparks, Pre-flights, Players, Engagement
  async getSparks(status?: string): Promise<any[]> {
    const query = status ? `?status=${status}` : '';
    return request(`/sparks${query}`);
  },

  async getSparkById(id: string): Promise<any> {
    return request(`/sparks/${id}`);
  },

  async getPreflights(sparkId?: string): Promise<any[]> {
    const query = sparkId ? `?spark_id=${sparkId}` : '';
    return request(`/preflights${query}`);
  },

  async getPreflightById(id: string): Promise<any> {
    return request(`/preflights/${id}`);
  },

  async getPlayers(domain?: string): Promise<any[]> {
    const query = domain ? `?domain=${domain}` : '';
    return request(`/players${query}`);
  },

  async getPlayerById(id: string): Promise<any> {
    return request(`/players/${id}`);
  },

  async trackEngagement(data: {
    entity_type: string;
    entity_id: string;
    action: string;
    rating?: number;
  }): Promise<any> {
    return request('/engagement', {
      method: 'POST',
      body: JSON.stringify(data)
    });
  }
};
