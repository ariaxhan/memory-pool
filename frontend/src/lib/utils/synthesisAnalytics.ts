/**
 * Analytics and insights for synthesis outputs
 */
import type { SynthesisOutput } from '$lib/stores/synthesis';
import { extractKeywords } from './textAnalysis';

export interface SynthesisStats {
  total: number;
  byType: Record<string, number>;
  avgConcentrationByType: Record<string, number>;
  highestConcentration: SynthesisOutput[];
  dangerZones: SynthesisOutput[]; // High-concentration toxins
  medicineCabinet: SynthesisOutput[]; // High-concentration medicines
  patternEchoes: PatternEcho[];
  sourceFertility: SourceFertility[];
}

export interface PatternEcho {
  keyword: string;
  count: number;
  syntheses: SynthesisOutput[];
}

export interface SourceFertility {
  sourceId: string;
  count: number;
  syntheses: SynthesisOutput[];
}

export interface SemanticCluster {
  theme: string;
  syntheses: SynthesisOutput[];
  keywords: string[];
}

/**
 * Calculate comprehensive statistics for synthesis outputs
 */
export function calculateStats(syntheses: SynthesisOutput[]): SynthesisStats {
  const byType: Record<string, number> = {};
  const concentrationByType: Record<string, number[]> = {};
  
  // Count by type and collect concentrations
  syntheses.forEach(s => {
    byType[s.type] = (byType[s.type] || 0) + 1;
    if (!concentrationByType[s.type]) {
      concentrationByType[s.type] = [];
    }
    concentrationByType[s.type].push(s.concentration);
  });

  // Calculate average concentration by type
  const avgConcentrationByType: Record<string, number> = {};
  Object.keys(concentrationByType).forEach(type => {
    const concentrations = concentrationByType[type];
    avgConcentrationByType[type] = 
      concentrations.reduce((a, b) => a + b, 0) / concentrations.length;
  });

  // Get highest concentration items (4 or 5)
  const highestConcentration = syntheses
    .filter(s => s.concentration >= 4)
    .sort((a, b) => b.concentration - a.concentration)
    .slice(0, 10);

  // Danger zones: high-concentration toxins
  const dangerZones = syntheses
    .filter(s => s.type === 'toxin' && s.concentration >= 4)
    .sort((a, b) => b.concentration - a.concentration)
    .slice(0, 5);

  // Medicine cabinet: high-concentration medicines
  const medicineCabinet = syntheses
    .filter(s => s.type === 'medicine' && s.concentration >= 4)
    .sort((a, b) => b.concentration - a.concentration)
    .slice(0, 5);

  // Pattern echoes: recurring keywords in labels
  const patternEchoes = findPatternEchoes(syntheses);

  // Source fertility: which memory matter generates most syntheses
  const sourceFertility = calculateSourceFertility(syntheses);

  return {
    total: syntheses.length,
    byType,
    avgConcentrationByType,
    highestConcentration,
    dangerZones,
    medicineCabinet,
    patternEchoes,
    sourceFertility
  };
}

/**
 * Find recurring patterns/keywords across synthesis labels
 */
function findPatternEchoes(syntheses: SynthesisOutput[]): PatternEcho[] {
  const keywordMap = new Map<string, SynthesisOutput[]>();

  syntheses.forEach(s => {
    // Extract keywords from label and description
    const text = `${s.label} ${s.description}`.toLowerCase();
    const keywords = extractKeywords(text, 3); // Get top 3 keywords

    keywords.forEach(keyword => {
      if (!keywordMap.has(keyword)) {
        keywordMap.set(keyword, []);
      }
      keywordMap.get(keyword)!.push(s);
    });
  });

  // Convert to array and filter for patterns that appear 3+ times
  const echoes: PatternEcho[] = [];
  keywordMap.forEach((syntheses, keyword) => {
    if (syntheses.length >= 3) {
      echoes.push({
        keyword,
        count: syntheses.length,
        syntheses
      });
    }
  });

  // Sort by count descending
  return echoes.sort((a, b) => b.count - a.count).slice(0, 10);
}

/**
 * Calculate which source matter IDs are most productive
 */
function calculateSourceFertility(syntheses: SynthesisOutput[]): SourceFertility[] {
  const sourceMap = new Map<string, SynthesisOutput[]>();

  syntheses.forEach(s => {
    const sources = s.derived_from.split(/[,|]/).map(id => id.trim());
    sources.forEach(sourceId => {
      if (!sourceMap.has(sourceId)) {
        sourceMap.set(sourceId, []);
      }
      sourceMap.get(sourceId)!.push(s);
    });
  });

  // Convert to array
  const fertility: SourceFertility[] = [];
  sourceMap.forEach((syntheses, sourceId) => {
    fertility.push({
      sourceId,
      count: syntheses.length,
      syntheses
    });
  });

  // Sort by count descending and take top 10
  return fertility.sort((a, b) => b.count - a.count).slice(0, 10);
}

/**
 * Group syntheses into semantic clusters based on themes
 */
export function createSemanticClusters(syntheses: SynthesisOutput[]): SemanticCluster[] {
  // Extract all keywords from all syntheses
  const allKeywords = new Set<string>();
  const synthesisKeywords = new Map<string, string[]>();

  syntheses.forEach(s => {
    const text = `${s.label} ${s.description}`.toLowerCase();
    const keywords = extractKeywords(text, 5);
    synthesisKeywords.set(s.id, keywords);
    keywords.forEach(k => allKeywords.add(k));
  });

  // Find the most common keywords to use as cluster themes
  const keywordFrequency = new Map<string, number>();
  synthesisKeywords.forEach(keywords => {
    keywords.forEach(k => {
      keywordFrequency.set(k, (keywordFrequency.get(k) || 0) + 1);
    });
  });

  // Get top 8 keywords as cluster themes
  const topKeywords = Array.from(keywordFrequency.entries())
    .sort((a, b) => b[1] - a[1])
    .slice(0, 8)
    .map(([keyword]) => keyword);

  // Assign syntheses to clusters
  const clusters: SemanticCluster[] = topKeywords.map(theme => ({
    theme,
    syntheses: [],
    keywords: [theme]
  }));

  // Add an "other" cluster
  clusters.push({
    theme: 'other',
    syntheses: [],
    keywords: []
  });

  // Assign each synthesis to its best matching cluster
  syntheses.forEach(s => {
    const keywords = synthesisKeywords.get(s.id) || [];
    let bestCluster = clusters[clusters.length - 1]; // Default to "other"
    let bestMatch = 0;

    clusters.slice(0, -1).forEach(cluster => {
      const matches = keywords.filter(k => cluster.keywords.includes(k)).length;
      if (matches > bestMatch) {
        bestMatch = matches;
        bestCluster = cluster;
      }
    });

    bestCluster.syntheses.push(s);
  });

  // Filter out empty clusters and sort by size
  return clusters
    .filter(c => c.syntheses.length > 0)
    .sort((a, b) => b.syntheses.length - a.syntheses.length);
}

/**
 * Find related syntheses (those that share source matter)
 */
export function findRelatedSyntheses(
  synthesis: SynthesisOutput,
  allSyntheses: SynthesisOutput[]
): SynthesisOutput[] {
  const sources = new Set(synthesis.derived_from.split(/[,|]/).map(id => id.trim()));
  
  return allSyntheses
    .filter(s => s.id !== synthesis.id)
    .filter(s => {
      const otherSources = s.derived_from.split(/[,|]/).map(id => id.trim());
      return otherSources.some(source => sources.has(source));
    })
    .slice(0, 10); // Limit to 10 related items
}

/**
 * Find potential antidotes for a toxin
 * (medicines or fuels that share source matter or have semantic similarity)
 */
export function findAntidotes(
  toxin: SynthesisOutput,
  allSyntheses: SynthesisOutput[]
): SynthesisOutput[] {
  if (toxin.type !== 'toxin') return [];

  const sources = new Set(toxin.derived_from.split(/[,|]/).map(id => id.trim()));
  const toxinKeywords = extractKeywords(
    `${toxin.label} ${toxin.description}`.toLowerCase(),
    5
  );

  // Find medicines and fuels
  const candidates = allSyntheses.filter(
    s => s.type === 'medicine' || s.type === 'fuel'
  );

  // Score each candidate
  const scored = candidates.map(candidate => {
    let score = 0;

    // Shared sources (strong signal)
    const candidateSources = candidate.derived_from.split(/[,|]/).map(id => id.trim());
    const sharedSources = candidateSources.filter(source => sources.has(source)).length;
    score += sharedSources * 3;

    // Semantic similarity (weaker signal)
    const candidateKeywords = extractKeywords(
      `${candidate.label} ${candidate.description}`.toLowerCase(),
      5
    );
    const sharedKeywords = candidateKeywords.filter(k => toxinKeywords.includes(k)).length;
    score += sharedKeywords;

    // Prefer high concentration
    score += candidate.concentration * 0.5;

    return { synthesis: candidate, score };
  });

  // Return top 5 antidotes
  return scored
    .filter(s => s.score > 0)
    .sort((a, b) => b.score - a.score)
    .slice(0, 5)
    .map(s => s.synthesis);
}




