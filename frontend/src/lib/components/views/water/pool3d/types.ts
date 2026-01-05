/**
 * Types for 3D pool visualization
 */

export type SynthesisType = 'medicine' | 'material' | 'fuel' | 'toxin' | 'unknown';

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

export interface PoolHealthState {
	health: 'thriving' | 'stressed' | 'traumatized' | 'dissociated';
	matterCount: number;
	snapshotDate: Date | null;
	distressSignals: string[];
	contamination: string[];
}

export interface Current {
	person: string;
	strength: number;
	temperature: number;
	sourcePosition: { x: number; z: number };
}
