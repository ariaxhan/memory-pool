/**
 * Transform API responses to Pool visualization models
 * Adds computed visual properties for 3D rendering
 */

import type { ApiMatter, ApiSynthesis, ApiPoolState, SynthesisType } from './types';

// Pool Memory with visual properties
export interface PoolMemory {
	id: string;
	raw: string;
	preview: string;
	timestamp: Date;
	layers: string[];
	tags: string[];
	toxicity: number; // normalized 0-1
	nutrient: number; // normalized 0-1
	decayState: 'fresh' | 'composting' | 'inert';
	position: { x: number; y: number; z: number };
	size: number;
	glow: number;
	name?: string;
	linkedIds: string[];
}

// Pool Output (synthesis) with visual properties
export interface PoolOutput {
	id: string;
	type: SynthesisType;
	label: string;
	description: string;
	application: string;
	derivedFrom: string[];
	concentration: number; // normalized 0-1
	harvestDate: Date;
	position: { x: number; y: number; z: number };
	size: number;
	glow: number;
}

// Pool Health state
export interface PoolHealthState {
	health: 'thriving' | 'stressed' | 'traumatized' | 'dissociated';
	matterCount: number;
	snapshotDate: Date | null;
	distressSignals: string[];
	contamination: string[];
}

// Layer clustering positions
const LAYER_POSITIONS: Record<string, number> = {
	self: -2,
	work: -1,
	relational: 0,
	environmental: 1,
	financial: 2
};

// Synthesis type positions (circular around center)
const TYPE_ANGLES: Record<SynthesisType, number> = {
	medicine: 0,
	material: Math.PI * 0.4,
	fuel: Math.PI * 0.8,
	toxin: Math.PI * 1.2,
	unknown: Math.PI * 1.6
};

function truncate(text: string, maxLength: number = 80): string {
	if (text.length <= maxLength) return text;
	return text.slice(0, maxLength - 3) + '...';
}

function normalize(value: number, min: number, max: number): number {
	return Math.max(0, Math.min(1, (value - min) / (max - min)));
}

function getAgeDepth(timestamp: Date, now: Date = new Date()): number {
	const ageMs = now.getTime() - timestamp.getTime();
	const ageDays = ageMs / (1000 * 60 * 60 * 24);
	// Deeper = older, max depth at ~1 year
	return Math.min(10, ageDays / 36.5);
}

export function transformMatter(api: ApiMatter, index: number = 0): PoolMemory {
	const timestamp = new Date(api.timestamp_actual);
	const layers = api.layers ? api.layers.split('|').filter(Boolean) : [];
	const tags = api.tags ? api.tags.split(',').map((t) => t.trim()).filter(Boolean) : [];
	const linkedIds = api.linked_matter
		? api.linked_matter.split(',').map((id) => id.trim()).filter(Boolean)
		: [];

	// Normalize metrics
	const toxicity = normalize(api.toxicity, 0, 5);
	const nutrient = normalize(api.nutrient_density, 0, 5);

	// Calculate position
	const primaryLayer = layers[0] || 'self';
	const x = (LAYER_POSITIONS[primaryLayer] ?? 0) + (Math.random() - 0.5) * 0.8;
	const y = (nutrient - toxicity) * 2 + (Math.random() - 0.5) * 0.5;
	const z = -getAgeDepth(timestamp) + (Math.random() - 0.5) * 0.3;

	// Visual properties
	const size = 0.1 + nutrient * 0.15;
	const glow = toxicity > 0.6 ? toxicity : nutrient * 0.5;

	return {
		id: api.id,
		raw: api.raw,
		preview: truncate(api.raw),
		timestamp,
		layers,
		tags,
		toxicity,
		nutrient,
		decayState: api.decay_state,
		position: { x, y, z },
		size,
		glow,
		name: api.name,
		linkedIds
	};
}

export function transformSynthesis(api: ApiSynthesis, index: number = 0): PoolOutput {
	const harvestDate = new Date(api.harvest_date);
	const derivedFrom = api.derived_from
		? api.derived_from.split(',').map((id) => id.trim()).filter(Boolean)
		: [];

	// Normalize concentration
	const concentration = normalize(api.concentration, 1, 5);

	// Position by type in circular arrangement
	const angle = TYPE_ANGLES[api.type] || 0;
	const radius = 3 + concentration * 1.5;
	const x = Math.cos(angle) * radius;
	const z = Math.sin(angle) * radius;
	const y = 2 + concentration * 0.5 + (Math.random() - 0.5) * 0.3;

	// Visual properties
	const size = 0.15 + concentration * 0.2;
	const glow = concentration;

	return {
		id: api.id,
		type: api.type,
		label: api.label,
		description: api.description,
		application: api.application,
		derivedFrom,
		concentration,
		harvestDate,
		position: { x, y, z },
		size,
		glow
	};
}

export function transformPoolState(api: ApiPoolState): PoolHealthState {
	return {
		health: api.health,
		matterCount: api.matter_count,
		snapshotDate: api.snapshot_date ? new Date(api.snapshot_date) : null,
		distressSignals: api.distress_signals
			? api.distress_signals.split(',').map((s) => s.trim()).filter(Boolean)
			: [],
		contamination: api.contamination
			? api.contamination.split(',').map((s) => s.trim()).filter(Boolean)
			: []
	};
}
