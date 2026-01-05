/**
 * View state management - WASD navigation between pool visualizations
 *
 * W = Water (3D Threlte pool)
 * A = Atlas (dashboard with sidebar)
 * S = Scroll (layered 2D pool)
 * D = Depth (text pool - fragments in noise)
 */

export type ViewMode = 'water' | 'atlas' | 'scroll' | 'depth';

// View state
let _currentView = $state<ViewMode>('atlas');
let _previousView = $state<ViewMode>('atlas');
let _isTransitioning = $state(false);
let _viewHistory = $state<ViewMode[]>(['atlas']);

// Easter egg tracking
let _konamiProgress = $state(0);
let _secretsUnlocked = $state<string[]>([]);
let _totalTimeInPool = $state(0);
let _keystrokePattern = $state<string[]>([]);

const KONAMI_CODE = ['ArrowUp', 'ArrowUp', 'ArrowDown', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'ArrowLeft', 'ArrowRight', 'b', 'a'];

// View metadata
export const VIEW_INFO: Record<ViewMode, {
	key: string;
	name: string;
	description: string;
	fullscreen: boolean;
	emoji: string;
}> = {
	water: {
		key: 'W',
		name: 'Water',
		description: '3D pool visualization',
		fullscreen: true,
		emoji: '' // no emojis per design rules
	},
	atlas: {
		key: 'A',
		name: 'Atlas',
		description: 'Dashboard overview',
		fullscreen: false,
		emoji: ''
	},
	scroll: {
		key: 'S',
		name: 'Scroll',
		description: 'Layered depth scroll',
		fullscreen: true,
		emoji: ''
	},
	depth: {
		key: 'D',
		name: 'Depth',
		description: 'Text fragments in noise',
		fullscreen: true,
		emoji: ''
	}
};

export const views = {
	// Getters
	get current() { return _currentView; },
	get previous() { return _previousView; },
	get isTransitioning() { return _isTransitioning; },
	get isFullscreen() { return VIEW_INFO[_currentView].fullscreen; },
	get history() { return _viewHistory; },
	get info() { return VIEW_INFO[_currentView]; },

	// Easter egg getters
	get secretsUnlocked() { return _secretsUnlocked; },
	get konamiUnlocked() { return _secretsUnlocked.includes('konami'); },
	get totalTimeInPool() { return _totalTimeInPool; },

	// Navigation
	navigate(to: ViewMode) {
		if (to === _currentView || _isTransitioning) return;

		_isTransitioning = true;
		_previousView = _currentView;
		_currentView = to;
		_viewHistory = [..._viewHistory.slice(-9), to]; // Keep last 10

		// Secret: visiting all views unlocks something
		const uniqueViews = new Set(_viewHistory);
		if (uniqueViews.size === 4 && !_secretsUnlocked.includes('explorer')) {
			_secretsUnlocked = [..._secretsUnlocked, 'explorer'];
			console.log('%c[SYNTHESIS POOL] Explorer achievement unlocked. You\'ve seen all depths.',
				'color: #5ccfe6; font-weight: bold;');
		}

		setTimeout(() => {
			_isTransitioning = false;
		}, 500);
	},

	goBack() {
		if (_viewHistory.length > 1) {
			const history = [..._viewHistory];
			history.pop();
			const previous = history[history.length - 1] || 'atlas';
			_viewHistory = history;
			this.navigate(previous);
		}
	},

	// Handle keyboard input
	handleKeydown(e: KeyboardEvent): boolean {
		// Don't intercept if in input
		if (e.target instanceof HTMLInputElement || e.target instanceof HTMLTextAreaElement) {
			return false;
		}

		// Track keystroke pattern for easter eggs
		_keystrokePattern = [..._keystrokePattern.slice(-20), e.key];

		// Check konami code
		if (e.key === KONAMI_CODE[_konamiProgress]) {
			_konamiProgress++;
			if (_konamiProgress === KONAMI_CODE.length) {
				_konamiProgress = 0;
				if (!_secretsUnlocked.includes('konami')) {
					_secretsUnlocked = [..._secretsUnlocked, 'konami'];
					console.log('%c[SYNTHESIS POOL] %cKonami code activated. The pool remembers.',
						'color: #e6a959; font-weight: bold;',
						'color: #9d7cd8;');
					console.log('%c       ___', 'color: #5ccfe6');
					console.log('%c      /   \\', 'color: #5ccfe6');
					console.log('%c     | o o |', 'color: #5ccfe6');
					console.log('%c      \\ _ /', 'color: #5ccfe6');
					console.log('%c       | |', 'color: #5ccfe6');
					console.log('%c      _|_|_', 'color: #5ccfe6');
					return true;
				}
			}
		} else if (e.key === KONAMI_CODE[0]) {
			_konamiProgress = 1;
		} else {
			_konamiProgress = 0;
		}

		// Check for "pool" typed
		const lastFour = _keystrokePattern.slice(-4).join('');
		if (lastFour === 'pool' && !_secretsUnlocked.includes('pool-whisper')) {
			_secretsUnlocked = [..._secretsUnlocked, 'pool-whisper'];
			console.log('%c[SYNTHESIS POOL] You called? I\'m listening...',
				'color: #41b5a0; font-style: italic;');
		}

		// Check for "help" typed
		const lastFourHelp = _keystrokePattern.slice(-4).join('');
		if (lastFourHelp === 'help' && !_secretsUnlocked.includes('help-seeker')) {
			_secretsUnlocked = [..._secretsUnlocked, 'help-seeker'];
			console.log('%c[SYNTHESIS POOL] Help is always here. Press ? for shortcuts.',
				'color: #6b9fff;');
		}

		// WASD navigation (case insensitive)
		const key = e.key.toLowerCase();

		if (key === 'w') {
			e.preventDefault();
			this.navigate('water');
			return true;
		}
		if (key === 'a') {
			e.preventDefault();
			this.navigate('atlas');
			return true;
		}
		if (key === 's') {
			e.preventDefault();
			this.navigate('scroll');
			return true;
		}
		if (key === 'd') {
			e.preventDefault();
			this.navigate('depth');
			return true;
		}

		// Escape returns to atlas from fullscreen views
		if (e.key === 'Escape' && VIEW_INFO[_currentView].fullscreen) {
			e.preventDefault();
			this.navigate('atlas');
			return true;
		}

		return false;
	},

	// Time tracking for easter eggs
	tick() {
		_totalTimeInPool++;

		// Secret: 5 minutes in the pool
		if (_totalTimeInPool === 300 && !_secretsUnlocked.includes('deep-diver')) {
			_secretsUnlocked = [..._secretsUnlocked, 'deep-diver'];
			console.log('%c[SYNTHESIS POOL] 5 minutes in the depths. The water knows you now.',
				'color: #9d7cd8; font-style: italic;');
		}

		// Secret: 30 minutes
		if (_totalTimeInPool === 1800 && !_secretsUnlocked.includes('pool-dweller')) {
			_secretsUnlocked = [..._secretsUnlocked, 'pool-dweller'];
			console.log('%c[SYNTHESIS POOL] You\'ve been here 30 minutes. Are you swimming or drowning?',
				'color: #e85a5a;');
		}
	},

	// Check for secret patterns
	checkPattern(pattern: string): boolean {
		const recent = _keystrokePattern.slice(-pattern.length).join('');
		return recent === pattern;
	},

	// Unlock a secret manually
	unlockSecret(secret: string) {
		if (!_secretsUnlocked.includes(secret)) {
			_secretsUnlocked = [..._secretsUnlocked, secret];
		}
	}
};
