/**
 * API response types matching backend models
 * Based on: models.py, api/routes/matter.py, pool.py, synthesis.py, settings.py
 */

// Enums matching backend
export type TimestampConfidence = 'exact' | 'month' | 'quarter' | 'fuzzy';
export type DecayState = 'fresh' | 'composting' | 'inert';
export type SynthesisType = 'medicine' | 'material' | 'fuel' | 'toxin' | 'unknown';
export type PoolHealth = 'thriving' | 'stressed' | 'traumatized' | 'dissociated';

// Memory Matter from GET /matter
export interface ApiMatter {
	id: string;
	timestamp_actual: string;
	timestamp_confidence: TimestampConfidence;
	source_type: string;
	source_date: string;
	raw: string;
	layers: string; // pipe-separated: work|self|relational
	tags: string; // comma-separated
	toxicity: number; // 0-5
	nutrient_density: number; // 0-5
	decay_state: DecayState;
	name?: string;
	pool_reaction?: string;
	linked_matter?: string; // comma-separated ids
}

// Synthesis Output from GET /synthesis
export interface ApiSynthesis {
	id: string;
	type: SynthesisType;
	derived_from: string; // comma-separated matter IDs
	concentration: number; // 1-5
	label: string;
	description: string;
	application: string;
	harvest_date: string;
}

// Pool State from GET /pool/state
export interface ApiPoolState {
	snapshot_date: string | null;
	health: PoolHealth;
	matter_count: number;
	active_synthesis: string;
	distress_signals: string;
	contamination: string;
}

// Pool Stats from GET /pool/stats
export interface ApiPoolStats {
	matter_count: number;
	synthesis_count: number;
	avg_toxicity: number;
	avg_nutrient: number;
	layer_distribution: Record<string, number>;
	type_distribution: Record<string, number>;
	decay_distribution: Record<string, number>;
}

// People from GET /settings/people
export interface ApiPeopleResponse {
	people: string[];
	aliases: Record<string, string>;
}

// Request body for POST /matter
export interface MatterCreateRequest {
	timestamp_actual: string;
	timestamp_confidence?: TimestampConfidence;
	source_type?: string;
	raw: string;
	layers: string;
	tags: string;
	toxicity: number;
	nutrient_density: number;
	decay_state?: DecayState;
	name?: string;
	pool_reaction?: string;
	linked_matter?: string;
}

// Request body for POST /ingest/parse
export interface IngestParseRequest {
	raw_text: string;
	source_type?: string;
}

// Response from POST /ingest/parse
export interface IngestParseResponse {
	entries: Array<{
		timestamp_actual: string;
		timestamp_confidence: TimestampConfidence;
		raw: string;
		layers: string;
		tags: string;
		toxicity: number;
		nutrient_density: number;
		context: string;
	}>;
	summary: string;
}

// Request body for oracle queries
export interface OracleQueryRequest {
	query: string;
	mode?: 'patterns' | 'temporal' | 'relational';
}

// Response from oracle
export interface OracleResponse {
	response: string;
	sources?: string[];
	confidence?: number;
}
