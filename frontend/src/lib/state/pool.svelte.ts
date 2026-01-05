/**
 * Unified pool state management for all views
 * Handles selection, depth, and interaction state across Water, Scroll, and Depth views
 */

// Selection state
let _selectedId = $state<string | null>(null);
let _hoveredId = $state<string | null>(null);

// Depth/scroll state (0 = surface, 1 = floor)
let _depth = $state(0);

// View-specific toggles
let _showCurrents = $state(false);

// Data loading state
let _loading = $state(false);
let _error = $state<string | null>(null);

// Oracle/feed state
let _isOracleActive = $state(false);
let _isFeedActive = $state(false);
let _isStill = $state(false);

export const pool = {
	// Selection
	get selectedId() {
		return _selectedId;
	},
	set selectedId(id: string | null) {
		_selectedId = id;
	},

	get hoveredId() {
		return _hoveredId;
	},
	set hoveredId(id: string | null) {
		_hoveredId = id;
	},

	// Depth
	get depth() {
		return _depth;
	},
	set depth(d: number) {
		_depth = Math.max(0, Math.min(1, d));
	},

	// View toggles
	get showCurrents() {
		return _showCurrents;
	},
	set showCurrents(show: boolean) {
		_showCurrents = show;
	},

	// Loading state
	get loading() {
		return _loading;
	},
	set loading(value: boolean) {
		_loading = value;
	},

	get error() {
		return _error;
	},
	set error(value: string | null) {
		_error = value;
	},

	// Oracle/feed state
	get isOracleActive() {
		return _isOracleActive;
	},
	set isOracleActive(value: boolean) {
		_isOracleActive = value;
	},

	get isFeedActive() {
		return _isFeedActive;
	},
	set isFeedActive(value: boolean) {
		_isFeedActive = value;
	},

	get isStill() {
		return _isStill;
	},
	set isStill(value: boolean) {
		_isStill = value;
	},

	// Actions
	dive(amount: number = 0.1) {
		_depth = Math.min(1, _depth + amount);
	},

	rise(amount: number = 0.1) {
		_depth = Math.max(0, _depth - amount);
	},

	clearSelection() {
		_selectedId = null;
		_hoveredId = null;
	},

	toggleCurrents() {
		_showCurrents = !_showCurrents;
	},

	reset() {
		_selectedId = null;
		_hoveredId = null;
		_depth = 0;
		_showCurrents = false;
		_loading = false;
		_error = null;
		_isOracleActive = false;
		_isFeedActive = false;
		_isStill = false;
	}
};
