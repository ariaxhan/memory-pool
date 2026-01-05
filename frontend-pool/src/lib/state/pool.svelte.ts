/**
 * Pool state management using Svelte 5 runes
 * This file MUST use .svelte.ts extension to enable runes outside components
 */

import type { PoolMemory, PoolOutput, PoolHealthState } from '$lib/api/transforms';

// ============ DATA STATE ============

let _memories = $state<PoolMemory[]>([]);
let _outputs = $state<PoolOutput[]>([]);
let _health = $state<PoolHealthState | null>(null);
let _people = $state<string[]>([]);
let _loading = $state(false);
let _error = $state<string | null>(null);

// ============ UI STATE ============

let _selectedId = $state<string | null>(null);
let _viewDepth = $state(0); // 0 = surface, 1 = deep
let _isStill = $state(false); // stillness detected
let _isOracleActive = $state(false); // oracle input is open
let _isFeedActive = $state(false); // feed input is open

// ============ DERIVED VALUES ============

const _selectedMemory = $derived(
	_selectedId ? _memories.find((m) => m.id === _selectedId) ?? null : null
);

const _selectedOutput = $derived(
	_selectedId ? _outputs.find((o) => o.id === _selectedId) ?? null : null
);

const _selectedItem = $derived(_selectedMemory ?? _selectedOutput);

const _memoryCount = $derived(_memories.length);
const _outputCount = $derived(_outputs.length);

const _surfaceMemories = $derived(
	_memories.filter((m) => m.position.z > -3)
);

const _deepMemories = $derived(
	_memories.filter((m) => m.position.z <= -3)
);

// ============ EXPORTED POOL OBJECT ============

export const pool = {
	// Data getters
	get memories() {
		return _memories;
	},
	get outputs() {
		return _outputs;
	},
	get health() {
		return _health;
	},
	get people() {
		return _people;
	},
	get loading() {
		return _loading;
	},
	get error() {
		return _error;
	},

	// UI getters
	get selectedId() {
		return _selectedId;
	},
	get viewDepth() {
		return _viewDepth;
	},
	get isStill() {
		return _isStill;
	},
	get isOracleActive() {
		return _isOracleActive;
	},
	get isFeedActive() {
		return _isFeedActive;
	},

	// Derived getters
	get selectedMemory() {
		return _selectedMemory;
	},
	get selectedOutput() {
		return _selectedOutput;
	},
	get selectedItem() {
		return _selectedItem;
	},
	get memoryCount() {
		return _memoryCount;
	},
	get outputCount() {
		return _outputCount;
	},
	get surfaceMemories() {
		return _surfaceMemories;
	},
	get deepMemories() {
		return _deepMemories;
	},

	// Data setters
	set memories(value: PoolMemory[]) {
		_memories = value;
	},
	set outputs(value: PoolOutput[]) {
		_outputs = value;
	},
	set health(value: PoolHealthState | null) {
		_health = value;
	},
	set people(value: string[]) {
		_people = value;
	},
	set loading(value: boolean) {
		_loading = value;
	},
	set error(value: string | null) {
		_error = value;
	},

	// UI setters
	set selectedId(value: string | null) {
		_selectedId = value;
	},
	set viewDepth(value: number) {
		_viewDepth = Math.max(0, Math.min(1, value));
	},
	set isStill(value: boolean) {
		_isStill = value;
	},
	set isOracleActive(value: boolean) {
		_isOracleActive = value;
	},
	set isFeedActive(value: boolean) {
		_isFeedActive = value;
	},

	// Actions
	select(id: string | null) {
		_selectedId = id;
	},

	clearSelection() {
		_selectedId = null;
	},

	dive() {
		_viewDepth = Math.min(1, _viewDepth + 0.2);
	},

	rise() {
		_viewDepth = Math.max(0, _viewDepth - 0.2);
	},

	toggleStill() {
		_isStill = !_isStill;
	},

	reset() {
		_memories = [];
		_outputs = [];
		_health = null;
		_people = [];
		_loading = false;
		_error = null;
		_selectedId = null;
		_viewDepth = 0;
		_isStill = false;
		_isOracleActive = false;
		_isFeedActive = false;
	}
};
