/**
 * CSV parsing and validation utilities
 */

export interface ParsedRow {
  [key: string]: string | number | boolean | undefined;
  _invalidTimestamp?: boolean; // Internal flag for tracking sanitized timestamps
}

export interface ValidationError {
  row: number;
  field: string;
  message: string;
  severity?: 'error' | 'warning'; // warnings don't block import
}

const REQUIRED_FIELDS = ['timestamp_actual', 'raw', 'layers', 'toxicity', 'nutrient_density'];

const VALID_SOURCE_TYPES = ['journal', 'recall', 'artifact', 'external'];
const VALID_CONFIDENCE = ['exact', 'month', 'quarter', 'fuzzy'];
const VALID_DECAY_STATES = ['fresh', 'composting', 'inert'];

/**
 * Parse CSV content into array of row objects
 */
export function parseCSV(content: string): ParsedRow[] {
  const lines = content.trim().split('\n');
  if (lines.length < 2) return [];

  // Parse header
  const headers = parseCSVLine(lines[0]);

  // Parse data rows
  const rows: ParsedRow[] = [];
  for (let i = 1; i < lines.length; i++) {
    const line = lines[i].trim();
    if (!line) continue;

    const values = parseCSVLine(line);
    const row: ParsedRow = {};

    headers.forEach((header, index) => {
      const value = values[index] || '';
      // Convert numeric fields
      if (header === 'toxicity' || header === 'nutrient_density' || header === 'concentration') {
        row[header] = parseInt(value, 10) || 0;
      } else if (header === 'timestamp_actual') {
        // Sanitize timestamp_actual: if invalid format, set to null and flag it
        const dateStr = value.trim();
        if (dateStr && !/^\d{4}-\d{2}-\d{2}$/.test(dateStr)) {
          row[header] = ''; // Empty string will be treated as null by backend
          row._invalidTimestamp = true; // Flag for validation
        } else {
          row[header] = dateStr;
        }
      } else {
        row[header] = value;
      }
    });

    rows.push(row);
  }

  return rows;
}

/**
 * Parse a single CSV line, handling quoted fields
 */
function parseCSVLine(line: string): string[] {
  const result: string[] = [];
  let current = '';
  let inQuotes = false;

  for (let i = 0; i < line.length; i++) {
    const char = line[i];

    if (char === '"') {
      if (inQuotes && line[i + 1] === '"') {
        // Escaped quote
        current += '"';
        i++;
      } else {
        // Toggle quote mode
        inQuotes = !inQuotes;
      }
    } else if (char === ',' && !inQuotes) {
      result.push(current.trim());
      current = '';
    } else {
      current += char;
    }
  }

  result.push(current.trim());
  return result;
}

/**
 * Validate parsed rows for memory matter import
 */
export function validateMatterRows(rows: ParsedRow[]): ValidationError[] {
  const errors: ValidationError[] = [];

  rows.forEach((row, index) => {
    const rowNum = index + 2; // Account for header row and 1-indexing

    // Check required fields
    REQUIRED_FIELDS.forEach(field => {
      if (!row[field] && row[field] !== 0) {
        // Special handling for timestamp_actual with invalid format
        if (field === 'timestamp_actual' && row._invalidTimestamp) {
          errors.push({
            row: rowNum,
            field,
            message: 'Invalid date format - row will be skipped during import. Expected: YYYY-MM-DD',
            severity: 'warning'
          });
        } else {
          errors.push({
            row: rowNum,
            field,
            message: `Missing required field: ${field}`
          });
        }
      }
    });

    // Validate source_type
    if (row.source_type && !VALID_SOURCE_TYPES.includes(String(row.source_type))) {
      errors.push({
        row: rowNum,
        field: 'source_type',
        message: `Invalid source_type. Must be one of: ${VALID_SOURCE_TYPES.join(', ')}`
      });
    }

    // Validate timestamp_confidence
    if (row.timestamp_confidence && !VALID_CONFIDENCE.includes(String(row.timestamp_confidence))) {
      errors.push({
        row: rowNum,
        field: 'timestamp_confidence',
        message: `Invalid timestamp_confidence. Must be one of: ${VALID_CONFIDENCE.join(', ')}`
      });
    }

    // Validate decay_state
    if (row.decay_state && !VALID_DECAY_STATES.includes(String(row.decay_state))) {
      errors.push({
        row: rowNum,
        field: 'decay_state',
        message: `Invalid decay_state. Must be one of: ${VALID_DECAY_STATES.join(', ')}`
      });
    }

    // Validate toxicity range
    const toxicity = Number(row.toxicity);
    if (isNaN(toxicity) || toxicity < 0 || toxicity > 5) {
      errors.push({
        row: rowNum,
        field: 'toxicity',
        message: 'Toxicity must be a number between 0 and 5'
      });
    }

    // Validate nutrient_density range
    const nutrient = Number(row.nutrient_density);
    if (isNaN(nutrient) || nutrient < 0 || nutrient > 5) {
      errors.push({
        row: rowNum,
        field: 'nutrient_density',
        message: 'Nutrient density must be a number between 0 and 5'
      });
    }
  });

  return errors;
}

/**
 * Convert rows to CSV string for export
 */
export function rowsToCSV(rows: ParsedRow[], headers?: string[]): string {
  if (rows.length === 0) return '';

  const keys = headers || Object.keys(rows[0]);
  const lines: string[] = [];

  // Header line
  lines.push(keys.join(','));

  // Data lines
  rows.forEach(row => {
    const values = keys.map(key => {
      const value = row[key];
      if (value === undefined || value === null) return '';
      const str = String(value);
      // Quote if contains comma, newline, or quotes
      if (str.includes(',') || str.includes('\n') || str.includes('"')) {
        return `"${str.replace(/"/g, '""')}"`;
      }
      return str;
    });
    lines.push(values.join(','));
  });

  return lines.join('\n');
}
