/**
 * Text analysis utilities for processing memory matter content
 * Pure JavaScript implementation - no external NLP libraries needed
 */

/**
 * Common English stopwords to filter out from word frequency analysis
 */
export const STOPWORDS = new Set([
  'a', 'about', 'above', 'after', 'again', 'against', 'all', 'am', 'an', 'and', 'any', 'are',
  'as', 'at', 'be', 'because', 'been', 'before', 'being', 'below', 'between', 'both', 'but',
  'by', 'can', 'did', 'do', 'does', 'doing', 'don', 'down', 'during', 'each', 'few', 'for',
  'from', 'further', 'had', 'has', 'have', 'having', 'he', 'her', 'here', 'hers', 'herself',
  'him', 'himself', 'his', 'how', 'i', 'if', 'in', 'into', 'is', 'it', 'its', 'itself', 'just',
  'me', 'might', 'more', 'most', 'must', 'my', 'myself', 'no', 'nor', 'not', 'now', 'of', 'off',
  'on', 'once', 'only', 'or', 'other', 'our', 'ours', 'ourselves', 'out', 'over', 'own', 'same',
  'she', 'should', 'so', 'some', 'such', 'than', 'that', 'the', 'their', 'theirs', 'them',
  'themselves', 'then', 'there', 'these', 'they', 'this', 'those', 'through', 'to', 'too',
  'under', 'until', 'up', 'very', 'was', 'we', 'were', 'what', 'when', 'where', 'which', 'while',
  'who', 'whom', 'why', 'will', 'with', 'would', 'you', 'your', 'yours', 'yourself', 'yourselves',
  // Contractions
  "don't", "doesn't", "didn't", "can't", "couldn't", "won't", "wouldn't", "shouldn't",
  "isn't", "aren't", "wasn't", "weren't", "haven't", "hasn't", "hadn't", "i'm", "i've",
  "i'll", "i'd", "you're", "you've", "you'll", "you'd", "he's", "he'll", "she's", "she'll",
  "it's", "it'll", "we're", "we've", "we'll", "we'd", "they're", "they've", "they'll", "they'd",
  "that's", "there's", "here's", "what's", "who's", "where's", "when's", "why's", "how's"
]);

/**
 * Positive sentiment words (simplified list)
 */
export const POSITIVE_WORDS = new Set([
  'good', 'great', 'excellent', 'amazing', 'wonderful', 'fantastic', 'love', 'loved', 'loving',
  'happy', 'happiness', 'joy', 'joyful', 'glad', 'pleased', 'delighted', 'excited', 'exciting',
  'beautiful', 'perfect', 'brilliant', 'awesome', 'incredible', 'outstanding', 'superb',
  'positive', 'success', 'successful', 'achieve', 'achieved', 'accomplish', 'accomplished',
  'growth', 'improve', 'improved', 'improvement', 'better', 'best', 'grateful', 'gratitude',
  'blessed', 'fortunate', 'lucky', 'proud', 'pride', 'strength', 'strong', 'hope', 'hopeful',
  'optimistic', 'confidence', 'confident', 'peaceful', 'peace', 'calm', 'serene', 'content',
  'satisfied', 'fulfilling', 'rewarding', 'meaningful', 'valuable', 'worthy', 'capable',
  'effective', 'efficient', 'productive', 'progress', 'win', 'winning', 'victory', 'triumph',
  'thrive', 'thriving', 'flourish', 'bloom', 'shine', 'radiant', 'vibrant', 'alive', 'energetic'
]);

/**
 * Negative sentiment words (simplified list)
 */
export const NEGATIVE_WORDS = new Set([
  'bad', 'terrible', 'awful', 'horrible', 'worse', 'worst', 'hate', 'hated', 'hating',
  'sad', 'sadness', 'unhappy', 'miserable', 'depressed', 'depression', 'despair', 'hopeless',
  'anxious', 'anxiety', 'worried', 'worry', 'fear', 'scared', 'afraid', 'terrified', 'panic',
  'angry', 'anger', 'mad', 'furious', 'rage', 'frustrated', 'frustration', 'annoyed', 'irritated',
  'pain', 'painful', 'hurt', 'suffering', 'struggle', 'struggling', 'difficult', 'hard', 'tough',
  'fail', 'failed', 'failure', 'lose', 'losing', 'lost', 'loss', 'defeat', 'defeated',
  'weak', 'weakness', 'helpless', 'powerless', 'useless', 'worthless', 'inadequate', 'insufficient',
  'shame', 'ashamed', 'guilt', 'guilty', 'regret', 'sorry', 'mistake', 'error', 'wrong',
  'negative', 'problem', 'issue', 'trouble', 'crisis', 'disaster', 'damage', 'broken', 'ruined',
  'sick', 'illness', 'disease', 'tired', 'exhausted', 'drained', 'overwhelmed', 'stressed',
  'stress', 'burden', 'toxic', 'poison', 'decay', 'deteriorate', 'decline', 'collapse'
]);

/**
 * Tokenize text into words
 * @param text - Input text to tokenize
 * @returns Array of lowercase words
 */
export function tokenize(text: string): string[] {
  if (!text) return [];

  return text
    .toLowerCase()
    .replace(/[^\w\s'-]/g, ' ') // Keep letters, numbers, spaces, hyphens, apostrophes
    .split(/\s+/)
    .filter(word => word.length > 1); // Filter out single characters
}

/**
 * Calculate word frequency from text
 * @param text - Input text
 * @returns Map of word to frequency count
 */
export function getWordFrequency(text: string): Map<string, number> {
  const words = tokenize(text);
  const freq = new Map<string, number>();

  for (const word of words) {
    freq.set(word, (freq.get(word) || 0) + 1);
  }

  return freq;
}

/**
 * Get top N words from multiple texts
 * @param texts - Array of text strings
 * @param limit - Number of top words to return
 * @param excludeStopwords - Whether to filter out stopwords
 * @returns Array of {word, count} sorted by frequency
 */
export function getTopWords(
  texts: string[],
  limit: number = 50,
  excludeStopwords: boolean = true
): Array<{ word: string; count: number }> {
  const allText = texts.join(' ');
  const freq = getWordFrequency(allText);

  // Filter stopwords if requested
  const filtered = excludeStopwords
    ? Array.from(freq.entries()).filter(([word]) => !STOPWORDS.has(word))
    : Array.from(freq.entries());

  return filtered
    .sort((a, b) => b[1] - a[1])
    .slice(0, limit)
    .map(([word, count]) => ({ word, count }));
}

/**
 * Analyze sentiment of text using keyword matching
 * @param text - Input text
 * @returns Sentiment score from -1 (very negative) to 1 (very positive)
 */
export function analyzeSentiment(text: string): number {
  const words = tokenize(text);

  if (words.length === 0) return 0;

  let positiveCount = 0;
  let negativeCount = 0;

  for (const word of words) {
    if (POSITIVE_WORDS.has(word)) positiveCount++;
    if (NEGATIVE_WORDS.has(word)) negativeCount++;
  }

  const total = positiveCount + negativeCount;

  if (total === 0) return 0;

  // Normalize to -1 to 1 range
  return (positiveCount - negativeCount) / words.length;
}

/**
 * Get comprehensive text metrics
 * @param text - Input text
 * @returns Object with various text metrics
 */
export interface TextMetrics {
  wordCount: number;
  uniqueWords: number;
  avgWordLength: number;
  avgSentenceLength: number;
  sentiment: number;
  positiveWords: number;
  negativeWords: number;
}

export function getTextMetrics(text: string): TextMetrics {
  if (!text) {
    return {
      wordCount: 0,
      uniqueWords: 0,
      avgWordLength: 0,
      avgSentenceLength: 0,
      sentiment: 0,
      positiveWords: 0,
      negativeWords: 0
    };
  }

  const words = tokenize(text);
  const uniqueWords = new Set(words).size;

  // Average word length
  const totalChars = words.reduce((sum, word) => sum + word.length, 0);
  const avgWordLength = words.length > 0 ? totalChars / words.length : 0;

  // Sentence detection (simple)
  const sentences = text.split(/[.!?]+/).filter(s => s.trim().length > 0);
  const avgSentenceLength = sentences.length > 0 ? words.length / sentences.length : 0;

  // Count sentiment words
  let positiveWords = 0;
  let negativeWords = 0;
  for (const word of words) {
    if (POSITIVE_WORDS.has(word)) positiveWords++;
    if (NEGATIVE_WORDS.has(word)) negativeWords++;
  }

  const sentiment = analyzeSentiment(text);

  return {
    wordCount: words.length,
    uniqueWords,
    avgWordLength: Math.round(avgWordLength * 10) / 10,
    avgSentenceLength: Math.round(avgSentenceLength * 10) / 10,
    sentiment: Math.round(sentiment * 1000) / 1000,
    positiveWords,
    negativeWords
  };
}

/**
 * Calculate Jaccard similarity between two texts
 * Jaccard index = |A ∩ B| / |A ∪ B|
 * @param text1 - First text
 * @param text2 - Second text
 * @returns Similarity score from 0 (no overlap) to 1 (identical)
 */
export function jaccardSimilarity(text1: string, text2: string): number {
  const words1 = new Set(tokenize(text1));
  const words2 = new Set(tokenize(text2));

  if (words1.size === 0 && words2.size === 0) return 1;
  if (words1.size === 0 || words2.size === 0) return 0;

  // Intersection
  const intersection = new Set([...words1].filter(word => words2.has(word)));

  // Union
  const union = new Set([...words1, ...words2]);

  return intersection.size / union.size;
}

/**
 * Find texts similar to target text
 * @param target - Target text to compare against
 * @param corpus - Array of texts to search
 * @param threshold - Minimum similarity score (0-1)
 * @returns Array of {text, index, similarity} sorted by similarity
 */
export function findSimilarTexts(
  target: string,
  corpus: string[],
  threshold: number = 0.3
): Array<{ text: string; index: number; similarity: number }> {
  const results: Array<{ text: string; index: number; similarity: number }> = [];

  for (let i = 0; i < corpus.length; i++) {
    const similarity = jaccardSimilarity(target, corpus[i]);
    if (similarity >= threshold) {
      results.push({ text: corpus[i], index: i, similarity });
    }
  }

  return results.sort((a, b) => b.similarity - a.similarity);
}

/**
 * Get shared words between two texts
 * Useful for explaining why texts are similar
 * @param text1 - First text
 * @param text2 - Second text
 * @param excludeStopwords - Whether to filter out stopwords
 * @returns Array of shared words sorted by frequency
 */
export function getSharedWords(
  text1: string,
  text2: string,
  excludeStopwords: boolean = true
): string[] {
  const words1 = new Set(tokenize(text1));
  const words2 = new Set(tokenize(text2));

  const shared = [...words1].filter(word => words2.has(word));

  if (excludeStopwords) {
    return shared.filter(word => !STOPWORDS.has(word));
  }

  return shared;
}

/**
 * Extract key phrases (bigrams and trigrams)
 * @param text - Input text
 * @param minFrequency - Minimum frequency to include
 * @returns Array of {phrase, count} sorted by frequency
 */
export function extractKeyPhrases(
  text: string,
  minFrequency: number = 2
): Array<{ phrase: string; count: number }> {
  const words = tokenize(text);
  const phrases = new Map<string, number>();

  // Bigrams (2-word phrases)
  for (let i = 0; i < words.length - 1; i++) {
    const bigram = `${words[i]} ${words[i + 1]}`;
    phrases.set(bigram, (phrases.get(bigram) || 0) + 1);
  }

  // Trigrams (3-word phrases)
  for (let i = 0; i < words.length - 2; i++) {
    const trigram = `${words[i]} ${words[i + 1]} ${words[i + 2]}`;
    phrases.set(trigram, (phrases.get(trigram) || 0) + 1);
  }

  return Array.from(phrases.entries())
    .filter(([_, count]) => count >= minFrequency)
    .sort((a, b) => b[1] - a[1])
    .map(([phrase, count]) => ({ phrase, count }));
}

/**
 * Extract keywords from text (alias for getTopWords)
 * @param text - Input text
 * @param limit - Number of keywords to return
 * @returns Array of keyword strings
 */
export function extractKeywords(text: string, limit: number = 10): string[] {
  return getTopWords([text], limit, true).map(item => item.word);
}
