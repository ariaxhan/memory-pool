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
  async chat(messages: { role: string; content: string }[], contextFilter?: Record<string, unknown>): Promise<any> {
    return request('/chat/', {
      method: 'POST',
      body: JSON.stringify({
        messages,
        context_filter: contextFilter,
        memory_limit: 20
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
  }
};
