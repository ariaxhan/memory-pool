/**
 * Shared Plotly theme configuration for all visualizations
 * Maintains visual consistency with the bioluminescent void theme
 */

import type { Layout, Config } from 'plotly.js-dist-min';

export const baseLayout: Partial<Layout> = {
  paper_bgcolor: 'transparent',
  plot_bgcolor: 'transparent',
  font: {
    family: 'Inter, sans-serif',
    color: '#a09a8c', // --text-secondary
    size: 11
  },
  margin: { t: 20, r: 20, b: 50, l: 50 },
  showlegend: true,
  legend: {
    orientation: 'h' as const,
    x: 0.5,
    xanchor: 'center' as const,
    y: -0.15,
    font: { size: 10, color: '#a09a8c' },
    bgcolor: 'transparent'
  },
  hovermode: 'closest' as const,
  dragmode: 'zoom' as const,
  xaxis: {
    gridcolor: 'rgba(255, 255, 255, 0.05)',
    zerolinecolor: 'rgba(255, 255, 255, 0.1)',
    color: '#a09a8c'
  },
  yaxis: {
    gridcolor: 'rgba(255, 255, 255, 0.05)',
    zerolinecolor: 'rgba(255, 255, 255, 0.1)',
    color: '#a09a8c'
  }
};

export const baseConfig: Partial<Config> = {
  displayModeBar: true,
  modeBarButtonsToRemove: [
    'toImage',
    'sendDataToCloud',
    'lasso2d',
    'autoScale2d',
    'hoverClosestCartesian',
    'hoverCompareCartesian',
    'toggleSpikelines'
  ],
  displaylogo: false,
  responsive: true,
  doubleClick: 'reset' as const,
  showTips: false
};

/**
 * Theme colors matching the bioluminescent void design system
 */
export const colors = {
  cyan: 'rgba(92, 207, 230, 0.8)',      // --glow-cyan: active signals
  teal: 'rgba(65, 181, 160, 0.8)',      // --glow-teal: healthy growth
  amber: 'rgba(230, 169, 89, 0.8)',     // --glow-amber: warnings
  coral: 'rgba(232, 90, 90, 0.8)',      // --glow-coral: errors/anomalies
  violet: 'rgba(157, 124, 216, 0.8)',   // --glow-violet: depth/inert

  // Decay state colors (from existing visualizations)
  fresh: 'rgba(65, 181, 160, 0.8)',
  composting: 'rgba(230, 169, 89, 0.8)',
  inert: 'rgba(107, 101, 96, 0.8)',

  // Gradient for heatmaps (dark to amber glow)
  heatmap: [
    [0, 'rgba(16, 21, 28, 0.9)'],      // --void-5: deepest
    [0.25, 'rgba(32, 42, 56, 0.8)'],   // --void-3
    [0.5, 'rgba(107, 101, 96, 0.6)'],  // inert
    [0.75, 'rgba(230, 169, 89, 0.7)'], // amber
    [1, 'rgba(230, 169, 89, 1)']       // full amber glow
  ]
};

/**
 * Generate toxicity gradient colors (for scatter plots, networks)
 * @param toxicity - Value from 0-5
 * @returns RGBA color string
 */
export function getToxicityColor(toxicity: number): string {
  const normalized = Math.max(0, Math.min(5, toxicity)) / 5;

  if (normalized < 0.4) {
    // Low toxicity: teal → cyan
    const t = normalized / 0.4;
    return `rgba(${65 + (92-65)*t}, ${181 + (207-181)*t}, ${160 + (230-160)*t}, 0.8)`;
  } else if (normalized < 0.7) {
    // Medium toxicity: cyan → amber
    const t = (normalized - 0.4) / 0.3;
    return `rgba(${92 + (230-92)*t}, ${207 + (169-207)*t}, ${230 + (89-230)*t}, 0.8)`;
  } else {
    // High toxicity: amber → coral
    const t = (normalized - 0.7) / 0.3;
    return `rgba(${230 + (232-230)*t}, ${169 + (90-169)*t}, ${89 + (90-89)*t}, 0.8)`;
  }
}

/**
 * Generate sentiment color (for timeline sentiment overlay)
 * @param sentiment - Value from -1 (negative) to 1 (positive)
 * @returns RGBA color string
 */
export function getSentimentColor(sentiment: number): string {
  const normalized = (sentiment + 1) / 2; // Convert -1..1 to 0..1

  if (normalized < 0.5) {
    // Negative: violet → gray
    const t = normalized / 0.5;
    return `rgba(${157 + (160-157)*t}, ${124 + (150-124)*t}, ${216 + (160-216)*t}, 0.8)`;
  } else {
    // Positive: gray → teal
    const t = (normalized - 0.5) / 0.5;
    return `rgba(${160 + (65-160)*t}, ${150 + (181-150)*t}, ${160 + (160-160)*t}, 0.8)`;
  }
}

/**
 * Marker symbols for different states
 */
export const symbols = {
  normal: 'circle',
  anomaly: 'star',
  cluster_center: 'diamond',
  selected: 'circle-open'
};

/**
 * Complete Plotly theme object (for backward compatibility)
 * Combines baseLayout with common defaults
 */
export const plotlyTheme = {
  ...baseLayout,
  autosize: true,
  responsive: true
};
