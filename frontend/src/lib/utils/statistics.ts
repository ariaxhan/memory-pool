/**
 * Statistical utilities for data analysis and pattern discovery
 * Pure JavaScript implementations of common statistical operations
 */

/**
 * Calculate the mean (average) of an array of numbers
 * @param values - Array of numbers
 * @returns Mean value
 */
export function mean(values: number[]): number {
  if (values.length === 0) return 0;
  return values.reduce((sum, val) => sum + val, 0) / values.length;
}

/**
 * Calculate the median of an array of numbers
 * @param values - Array of numbers
 * @returns Median value
 */
export function median(values: number[]): number {
  if (values.length === 0) return 0;

  const sorted = [...values].sort((a, b) => a - b);
  const mid = Math.floor(sorted.length / 2);

  return sorted.length % 2 === 0 ? (sorted[mid - 1] + sorted[mid]) / 2 : sorted[mid];
}

/**
 * Calculate the standard deviation of an array of numbers
 * @param values - Array of numbers
 * @returns Standard deviation
 */
export function standardDeviation(values: number[]): number {
  if (values.length === 0) return 0;

  const avg = mean(values);
  const squareDiffs = values.map(value => Math.pow(value - avg, 2));
  const avgSquareDiff = mean(squareDiffs);

  return Math.sqrt(avgSquareDiff);
}

/**
 * Calculate Pearson correlation coefficient between two arrays
 * @param x - First array of numbers
 * @param y - Second array of numbers
 * @returns Correlation coefficient (-1 to 1)
 */
export function correlation(x: number[], y: number[]): number {
  if (x.length !== y.length || x.length === 0) return 0;

  const n = x.length;
  const meanX = mean(x);
  const meanY = mean(y);

  let numerator = 0;
  let sumSquaredX = 0;
  let sumSquaredY = 0;

  for (let i = 0; i < n; i++) {
    const deltaX = x[i] - meanX;
    const deltaY = y[i] - meanY;

    numerator += deltaX * deltaY;
    sumSquaredX += deltaX * deltaX;
    sumSquaredY += deltaY * deltaY;
  }

  const denominator = Math.sqrt(sumSquaredX * sumSquaredY);

  return denominator === 0 ? 0 : numerator / denominator;
}

/**
 * Detect anomalies using z-score method
 * @param values - Array of numbers
 * @param threshold - Z-score threshold (default 2 = ~95% confidence)
 * @returns Array of indices of anomalous values
 */
export function detectAnomalies(values: number[], threshold: number = 2): number[] {
  if (values.length === 0) return [];

  const avg = mean(values);
  const std = standardDeviation(values);

  if (std === 0) return []; // No variance, no anomalies

  const anomalies: number[] = [];

  for (let i = 0; i < values.length; i++) {
    const zScore = Math.abs((values[i] - avg) / std);
    if (zScore > threshold) {
      anomalies.push(i);
    }
  }

  return anomalies;
}

/**
 * Calculate simple moving average
 * @param values - Array of numbers
 * @param windowSize - Size of the moving window
 * @returns Array of moving averages (same length as input, with NaN for insufficient data points)
 */
export function simpleMovingAverage(values: number[], windowSize: number): number[] {
  if (values.length === 0 || windowSize <= 0) return [];

  const result: number[] = [];

  for (let i = 0; i < values.length; i++) {
    if (i < windowSize - 1) {
      result.push(NaN); // Not enough data points yet
    } else {
      const window = values.slice(i - windowSize + 1, i + 1);
      result.push(mean(window));
    }
  }

  return result;
}

/**
 * Calculate exponential moving average
 * @param values - Array of numbers
 * @param alpha - Smoothing factor (0-1), higher = more weight on recent values
 * @returns Array of exponentially smoothed values
 */
export function exponentialMovingAverage(values: number[], alpha: number = 0.3): number[] {
  if (values.length === 0) return [];

  const result: number[] = [values[0]];

  for (let i = 1; i < values.length; i++) {
    result.push(alpha * values[i] + (1 - alpha) * result[i - 1]);
  }

  return result;
}

/**
 * Perform simple linear regression
 * @param x - Independent variable values
 * @param y - Dependent variable values
 * @returns Object with slope, intercept, and r-squared
 */
export function linearRegression(
  x: number[],
  y: number[]
): { slope: number; intercept: number; rSquared: number } {
  if (x.length !== y.length || x.length === 0) {
    return { slope: 0, intercept: 0, rSquared: 0 };
  }

  const n = x.length;
  const meanX = mean(x);
  const meanY = mean(y);

  let numerator = 0;
  let denominator = 0;

  for (let i = 0; i < n; i++) {
    numerator += (x[i] - meanX) * (y[i] - meanY);
    denominator += (x[i] - meanX) * (x[i] - meanX);
  }

  const slope = denominator === 0 ? 0 : numerator / denominator;
  const intercept = meanY - slope * meanX;

  // Calculate R-squared
  const corr = correlation(x, y);
  const rSquared = corr * corr;

  return { slope, intercept, rSquared };
}

/**
 * Predict y values using linear regression model
 * @param model - Regression model from linearRegression()
 * @param x - X values to predict for
 * @returns Array of predicted y values
 */
export function predict(model: { slope: number; intercept: number }, x: number[]): number[] {
  return x.map(xi => model.slope * xi + model.intercept);
}

/**
 * K-means clustering algorithm
 * @param points - Array of [x, y] points
 * @param k - Number of clusters
 * @param maxIterations - Maximum iterations (default 50)
 * @returns Object with cluster assignments and centroids
 */
export function kMeansClustering(
  points: [number, number][],
  k: number,
  maxIterations: number = 50
): {
  assignments: number[];
  centroids: [number, number][];
  iterations: number;
} {
  if (points.length === 0 || k <= 0) {
    return { assignments: [], centroids: [], iterations: 0 };
  }

  // Initialize centroids randomly from points
  const centroids: [number, number][] = [];
  const usedIndices = new Set<number>();

  while (centroids.length < Math.min(k, points.length)) {
    const idx = Math.floor(Math.random() * points.length);
    if (!usedIndices.has(idx)) {
      centroids.push([...points[idx]]);
      usedIndices.add(idx);
    }
  }

  let assignments = new Array(points.length).fill(0);
  let iterations = 0;

  for (let iter = 0; iter < maxIterations; iter++) {
    iterations++;
    let changed = false;

    // Assign points to nearest centroid
    for (let i = 0; i < points.length; i++) {
      const point = points[i];
      let minDist = Infinity;
      let cluster = 0;

      for (let j = 0; j < centroids.length; j++) {
        const dist = euclideanDistance(point, centroids[j]);
        if (dist < minDist) {
          minDist = dist;
          cluster = j;
        }
      }

      if (assignments[i] !== cluster) {
        assignments[i] = cluster;
        changed = true;
      }
    }

    if (!changed) break;

    // Update centroids
    for (let j = 0; j < centroids.length; j++) {
      const clusterPoints = points.filter((_, i) => assignments[i] === j);

      if (clusterPoints.length > 0) {
        const xMean = mean(clusterPoints.map(p => p[0]));
        const yMean = mean(clusterPoints.map(p => p[1]));
        centroids[j] = [xMean, yMean];
      }
    }
  }

  return { assignments, centroids, iterations };
}

/**
 * Calculate Euclidean distance between two points
 * @param p1 - First point [x, y]
 * @param p2 - Second point [x, y]
 * @returns Distance
 */
export function euclideanDistance(p1: [number, number], p2: [number, number]): number {
  const dx = p1[0] - p2[0];
  const dy = p1[1] - p2[1];
  return Math.sqrt(dx * dx + dy * dy);
}

/**
 * Normalize values to 0-1 range
 * @param values - Array of numbers
 * @returns Normalized array
 */
export function normalize(values: number[]): number[] {
  if (values.length === 0) return [];

  const min = Math.min(...values);
  const max = Math.max(...values);

  if (min === max) return values.map(() => 0.5);

  return values.map(v => (v - min) / (max - min));
}

/**
 * Calculate percentile rank of a value
 * @param value - Value to find percentile for
 * @param values - Array of all values
 * @returns Percentile (0-100)
 */
export function percentileRank(value: number, values: number[]): number {
  if (values.length === 0) return 0;

  const belowCount = values.filter(v => v < value).length;
  return (belowCount / values.length) * 100;
}

/**
 * Bin continuous values into discrete bins
 * @param values - Array of numbers to bin
 * @param binCount - Number of bins
 * @returns Array of bin indices
 */
export function binValues(values: number[], binCount: number): number[] {
  if (values.length === 0 || binCount <= 0) return [];

  const min = Math.min(...values);
  const max = Math.max(...values);
  const binSize = (max - min) / binCount;

  if (binSize === 0) return values.map(() => 0);

  return values.map(v => {
    const bin = Math.floor((v - min) / binSize);
    return Math.min(bin, binCount - 1); // Clamp to valid bin range
  });
}

/**
 * Calculate entropy (measure of randomness/diversity)
 * @param values - Array of discrete values
 * @returns Entropy value
 */
export function entropy(values: any[]): number {
  if (values.length === 0) return 0;

  const freq = new Map<any, number>();
  for (const val of values) {
    freq.set(val, (freq.get(val) || 0) + 1);
  }

  const total = values.length;
  let ent = 0;

  for (const count of freq.values()) {
    const p = count / total;
    ent -= p * Math.log2(p);
  }

  return ent;
}

/**
 * Calculate convex hull of points (for cluster boundary visualization)
 * Graham scan algorithm
 * @param points - Array of [x, y] points
 * @returns Array of [x, y] points forming the convex hull
 */
export function convexHull(points: [number, number][]): [number, number][] {
  if (points.length < 3) return points;

  // Find the bottom-most point (or left-most in case of tie)
  let bottom = points[0];
  for (const p of points) {
    if (p[1] < bottom[1] || (p[1] === bottom[1] && p[0] < bottom[0])) {
      bottom = p;
    }
  }

  // Sort points by polar angle with respect to bottom point
  const sorted = [...points].sort((a, b) => {
    const angleA = Math.atan2(a[1] - bottom[1], a[0] - bottom[0]);
    const angleB = Math.atan2(b[1] - bottom[1], b[0] - bottom[0]);
    return angleA - angleB;
  });

  const hull: [number, number][] = [sorted[0], sorted[1]];

  for (let i = 2; i < sorted.length; i++) {
    while (hull.length > 1 && ccw(hull[hull.length - 2], hull[hull.length - 1], sorted[i]) <= 0) {
      hull.pop();
    }
    hull.push(sorted[i]);
  }

  return hull;
}

/**
 * Counter-clockwise test for convex hull
 * @param p1 - First point
 * @param p2 - Second point
 * @param p3 - Third point
 * @returns Positive if counter-clockwise, negative if clockwise, 0 if collinear
 */
function ccw(p1: [number, number], p2: [number, number], p3: [number, number]): number {
  return (p2[0] - p1[0]) * (p3[1] - p1[1]) - (p2[1] - p1[1]) * (p3[0] - p1[0]);
}
