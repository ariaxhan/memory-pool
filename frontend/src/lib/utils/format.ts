/**
 * Formatting utilities for display
 */

/**
 * Format a date string for display
 */
export function formatDate(dateStr: string): string {
  if (!dateStr) return '';

  try {
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric'
    });
  } catch {
    return dateStr;
  }
}

/**
 * Format a date as relative time (e.g., "2 days ago")
 */
export function formatRelativeDate(dateStr: string): string {
  if (!dateStr) return '';

  try {
    const date = new Date(dateStr);
    const now = new Date();
    const diffMs = now.getTime() - date.getTime();
    const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24));

    if (diffDays === 0) return 'Today';
    if (diffDays === 1) return 'Yesterday';
    if (diffDays < 7) return `${diffDays} days ago`;
    if (diffDays < 30) return `${Math.floor(diffDays / 7)} weeks ago`;
    if (diffDays < 365) return `${Math.floor(diffDays / 30)} months ago`;
    return `${Math.floor(diffDays / 365)} years ago`;
  } catch {
    return dateStr;
  }
}

/**
 * Parse layers string to array
 */
export function parseLayers(layersStr: string): string[] {
  if (!layersStr) return [];
  return layersStr.split('|').map(l => l.trim()).filter(Boolean);
}

/**
 * Parse tags string to array
 */
export function parseTags(tagsStr: string): string[] {
  if (!tagsStr) return [];
  return tagsStr.split(',').map(t => t.trim()).filter(Boolean);
}

/**
 * Truncate text with ellipsis
 */
export function truncate(text: string, maxLength: number): string {
  if (!text || text.length <= maxLength) return text;
  return text.substring(0, maxLength - 3) + '...';
}

/**
 * Get toxicity level label
 */
export function getToxicityLabel(level: number): string {
  const labels = ['None', 'Minimal', 'Low', 'Moderate', 'High', 'Severe'];
  return labels[level] || 'Unknown';
}

/**
 * Get nutrient level label
 */
export function getNutrientLabel(level: number): string {
  const labels = ['Empty', 'Sparse', 'Low', 'Moderate', 'Rich', 'Abundant'];
  return labels[level] || 'Unknown';
}

/**
 * Get layer display color
 */
export function getLayerColor(layer: string): string {
  const colors: Record<string, string> = {
    work: 'var(--glow-amber)',
    self: 'var(--glow-violet)',
    relational: 'var(--glow-cyan)',
    environmental: 'var(--glow-teal)',
    financial: 'var(--glow-coral)'
  };
  return colors[layer.toLowerCase()] || 'var(--text-muted)';
}

/**
 * Get synthesis type icon
 */
export function getSynthesisIcon(type: string): string {
  const icons: Record<string, string> = {
    medicine: '✦',
    material: '◆',
    fuel: '◈',
    toxin: '◇',
    unknown: '○'
  };
  return icons[type] || '○';
}

/**
 * Get synthesis type color
 */
export function getSynthesisColor(type: string): string {
  const colors: Record<string, string> = {
    medicine: 'var(--glow-teal)',
    material: 'var(--glow-blue)',
    fuel: 'var(--glow-amber)',
    toxin: 'var(--glow-coral)',
    unknown: 'var(--text-muted)'
  };
  return colors[type] || 'var(--text-muted)';
}

/**
 * Get decay state display
 */
export function getDecayDisplay(state: string): { label: string; color: string } {
  const displays: Record<string, { label: string; color: string }> = {
    fresh: { label: 'Fresh', color: 'var(--glow-teal)' },
    composting: { label: 'Composting', color: 'var(--glow-amber)' },
    inert: { label: 'Inert', color: 'var(--text-muted)' }
  };
  return displays[state] || { label: state, color: 'var(--text-muted)' };
}
