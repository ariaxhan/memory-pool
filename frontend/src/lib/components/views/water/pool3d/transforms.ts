/**
 * Transform store data to 3D pool visualization models
 */

import type { MemoryMatter } from '$lib/stores/matter';
import type { SynthesisOutput } from '$lib/stores/synthesis';
import type { PoolMemory, PoolOutput, SynthesisType } from './types';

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

export function transformMatter(matter: MemoryMatter, index: number = 0): PoolMemory {
	const timestamp = new Date(matter.timestamp_actual);
	const layers = matter.layers ? matter.layers.split('|').filter(Boolean) : [];
	const tags = matter.tags ? matter.tags.split(',').map((t) => t.trim()).filter(Boolean) : [];
	const linkedIds = matter.linked_matter
		? matter.linked_matter.split(',').map((id) => id.trim()).filter(Boolean)
		: [];

	// Normalize metrics
	const toxicity = normalize(matter.toxicity, 0, 5);
	const nutrient = normalize(matter.nutrient_density, 0, 5);

	// Calculate position
	const primaryLayer = layers[0] || 'self';
	const x = (LAYER_POSITIONS[primaryLayer] ?? 0) + (Math.random() - 0.5) * 0.8;
	const y = (nutrient - toxicity) * 2 + (Math.random() - 0.5) * 0.5;
	const z = -getAgeDepth(timestamp) + (Math.random() - 0.5) * 0.3;

	// Visual properties
	const size = 0.1 + nutrient * 0.15;
	const glow = toxicity > 0.6 ? toxicity : nutrient * 0.5;

	return {
		id: matter.id,
		raw: matter.raw,
		preview: truncate(matter.raw),
		timestamp,
		layers,
		tags,
		toxicity,
		nutrient,
		decayState: matter.decay_state as 'fresh' | 'composting' | 'inert',
		position: { x, y, z },
		size,
		glow,
		name: matter.name,
		linkedIds
	};
}

export function transformSynthesis(synth: SynthesisOutput, index: number = 0): PoolOutput {
	const harvestDate = new Date(synth.harvest_date);
	const derivedFrom = synth.derived_from
		? synth.derived_from.split(',').map((id) => id.trim()).filter(Boolean)
		: [];

	// Normalize concentration
	const concentration = normalize(synth.concentration, 1, 5);

	// Position by type in circular arrangement
	const synthType = synth.type as SynthesisType;
	const angle = TYPE_ANGLES[synthType] || 0;
	const radius = 3 + concentration * 1.5;
	const x = Math.cos(angle) * radius;
	const z = Math.sin(angle) * radius;
	const y = 2 + concentration * 0.5 + (Math.random() - 0.5) * 0.3;

	// Visual properties
	const size = 0.15 + concentration * 0.2;
	const glow = concentration;

	return {
		id: synth.id,
		type: synthType,
		label: synth.label,
		description: synth.description,
		application: synth.application,
		derivedFrom,
		concentration,
		harvestDate,
		position: { x, y, z },
		size,
		glow
	};
}
