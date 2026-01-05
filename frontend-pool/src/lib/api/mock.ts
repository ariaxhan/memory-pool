/**
 * Mock data generators for development without backend
 */

import type { PoolMemory, PoolOutput, PoolHealthState } from './transforms';

const sampleContent = [
	"Had a breakthrough conversation about boundaries today. Finally said what I've been holding back for months.",
	"The project deadline moved up again. Third time this quarter. Starting to feel the pressure.",
	"Walked through the old neighborhood. So many memories flooding back.",
	"Financial review was better than expected. The budgeting system is working.",
	"Spent the morning journaling about childhood patterns. Heavy but necessary.",
	"Team meeting went sideways. Need to process what happened with Alex.",
	"Found an old letter from grandma. Read it three times.",
	"Late night coding session. Flow state for hours. Built something I'm proud of.",
	"Therapy session hit deep today. Tears I didn't know I was holding.",
	"Beach day with friends. Simple joy. No agenda. Just present.",
	"Realized I've been avoiding that conversation for weeks. Time to face it.",
	"The garden is thriving. Small wins matter.",
	"Dreams have been intense lately. Processing something big.",
	"Finally finished the book that's been on my nightstand for months.",
	"Conflict with partner resolved. Growth through friction.",
	"Noticed a pattern in how I respond to criticism. Working on it.",
	"Morning meditation felt different today. Deeper somehow.",
	"The old wound came up again. Still healing.",
	"Made a decision I've been putting off. Relief.",
	"Celebrating small progress. The compound effect is real."
];

const layers = ['work', 'self', 'relational', 'environmental', 'financial'];

export function generateMockMemories(count: number = 50): PoolMemory[] {
	return Array.from({ length: count }, (_, i) => {
		const timestamp = new Date(Date.now() - Math.random() * 365 * 24 * 60 * 60 * 1000);
		const toxicity = Math.random();
		const nutrient = Math.random();
		const selectedLayers = layers
			.filter(() => Math.random() > 0.6)
			.slice(0, Math.floor(Math.random() * 3) + 1);

		if (selectedLayers.length === 0) {
			selectedLayers.push(layers[Math.floor(Math.random() * layers.length)]);
		}

		const content = sampleContent[i % sampleContent.length];
		const ageDepth = Math.min(10, (Date.now() - timestamp.getTime()) / (1000 * 60 * 60 * 24 * 36.5));

		return {
			id: `mm_${String(i).padStart(4, '0')}`,
			raw: content,
			preview: content.slice(0, 80) + (content.length > 80 ? '...' : ''),
			timestamp,
			layers: selectedLayers,
			tags: ['pattern:recurring', 'growth', 'processing'].filter(() => Math.random() > 0.5),
			toxicity,
			nutrient,
			decayState: Math.random() > 0.7 ? 'composting' : Math.random() > 0.9 ? 'inert' : 'fresh',
			position: {
				x: (Math.random() - 0.5) * 4,
				y: (nutrient - toxicity) * 2 + (Math.random() - 0.5) * 0.5,
				z: -ageDepth + (Math.random() - 0.5) * 0.3
			},
			size: 0.1 + nutrient * 0.15,
			glow: toxicity > 0.6 ? toxicity : nutrient * 0.5,
			linkedIds: []
		};
	});
}

const outputLabels = {
	medicine: ['Boundary Protocol', 'Self-Compassion Ritual', 'Grounding Practice', 'Release Ceremony'],
	material: ['Foundation Stone', 'Resilience Crystal', 'Clarity Shard', 'Wisdom Deposit'],
	fuel: ['Motivation Reserve', 'Creative Spark', 'Drive Source', 'Passion Ember'],
	toxin: ['Resentment Cloud', 'Anxiety Fog', 'Grief Residue', 'Fear Shadow']
};

const typeAngles: Record<string, number> = {
	medicine: 0,
	material: Math.PI * 0.4,
	fuel: Math.PI * 0.8,
	toxin: Math.PI * 1.2
};

export function generateMockOutputs(count: number = 12): PoolOutput[] {
	const types: Array<'medicine' | 'material' | 'fuel' | 'toxin'> = ['medicine', 'material', 'fuel', 'toxin'];

	return Array.from({ length: count }, (_, i) => {
		const type = types[i % types.length];
		const typeLabels = outputLabels[type];
		const concentration = 0.3 + Math.random() * 0.7;
		const angle = typeAngles[type];
		const radius = 3 + concentration * 1.5;

		return {
			id: `so_${String(i).padStart(4, '0')}`,
			type,
			label: typeLabels[Math.floor(Math.random() * typeLabels.length)],
			description: `Synthesized from ${3 + Math.floor(Math.random() * 5)} memories about recurring patterns...`,
			application: 'Apply when facing similar situations',
			derivedFrom: [`mm_${String(Math.floor(Math.random() * 40)).padStart(4, '0')}`],
			concentration,
			harvestDate: new Date(Date.now() - Math.random() * 90 * 24 * 60 * 60 * 1000),
			position: {
				x: Math.cos(angle) * radius,
				y: 2 + concentration * 0.5 + (Math.random() - 0.5) * 0.3,
				z: Math.sin(angle) * radius
			},
			size: 0.15 + concentration * 0.2,
			glow: concentration
		};
	});
}

export function generateMockHealth(): PoolHealthState {
	const healthStates: Array<'thriving' | 'stressed' | 'traumatized' | 'dissociated'> =
		['thriving', 'stressed', 'traumatized', 'dissociated'];

	return {
		health: healthStates[Math.floor(Math.random() * 2)], // mostly thriving/stressed
		matterCount: 40 + Math.floor(Math.random() * 30),
		snapshotDate: new Date(),
		distressSignals: Math.random() > 0.7 ? ['processing old patterns'] : [],
		contamination: []
	};
}

export function generateMockPeople(): string[] {
	return ['Sarah', 'Mom', 'Alex', 'Dr. Chen', 'Jamie', 'Past Self'];
}
