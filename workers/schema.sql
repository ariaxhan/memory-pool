-- Memory Pool D1 Database Schema

-- Memory Matter table
CREATE TABLE IF NOT EXISTS memory_matter (
  id TEXT PRIMARY KEY,
  timestamp_actual DATE NOT NULL,
  timestamp_confidence TEXT DEFAULT 'exact',
  source_type TEXT DEFAULT 'journal',
  source_date DATE,
  raw TEXT NOT NULL,
  layers TEXT,
  tags TEXT,
  toxicity INTEGER DEFAULT 0,
  nutrient_density INTEGER DEFAULT 0,
  decay_state TEXT DEFAULT 'fresh',
  pool_reaction TEXT,
  linked_matter TEXT,
  name TEXT,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_memory_timestamp ON memory_matter(timestamp_actual);
CREATE INDEX IF NOT EXISTS idx_memory_toxicity ON memory_matter(toxicity);
CREATE INDEX IF NOT EXISTS idx_memory_nutrient ON memory_matter(nutrient_density);
CREATE INDEX IF NOT EXISTS idx_memory_layers ON memory_matter(layers);
CREATE INDEX IF NOT EXISTS idx_memory_tags ON memory_matter(tags);
CREATE INDEX IF NOT EXISTS idx_memory_decay ON memory_matter(decay_state);

-- Synthesis Outputs table
CREATE TABLE IF NOT EXISTS synthesis_outputs (
  id TEXT PRIMARY KEY,
  type TEXT NOT NULL,
  derived_from TEXT NOT NULL,
  concentration INTEGER DEFAULT 0,
  label TEXT,
  description TEXT,
  application TEXT,
  harvest_date DATETIME DEFAULT CURRENT_TIMESTAMP,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_synthesis_type ON synthesis_outputs(type);
CREATE INDEX IF NOT EXISTS idx_synthesis_date ON synthesis_outputs(harvest_date);

-- Pool States table
CREATE TABLE IF NOT EXISTS pool_states (
  snapshot_date DATETIME PRIMARY KEY,
  health REAL,
  matter_count INTEGER,
  active_synthesis INTEGER,
  distress_signals INTEGER,
  contamination REAL
);

CREATE INDEX IF NOT EXISTS idx_pool_date ON pool_states(snapshot_date);

-- User Config table
CREATE TABLE IF NOT EXISTS user_config (
  id TEXT PRIMARY KEY,
  user_name TEXT,
  relationship_names TEXT,
  setup_complete INTEGER DEFAULT 0,
  theme TEXT DEFAULT 'dark',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
