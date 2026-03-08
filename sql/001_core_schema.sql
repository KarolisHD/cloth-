-- Clothe MVP core schema aligned with CLOTHE_MASTER_PLAN section 21
CREATE TABLE IF NOT EXISTS users (
  id UUID PRIMARY KEY,
  email TEXT UNIQUE NOT NULL,
  locale TEXT NOT NULL DEFAULT 'en-US',
  units TEXT NOT NULL DEFAULT 'metric',
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS body_profiles (
  id UUID PRIMARY KEY,
  user_id UUID NOT NULL REFERENCES users(id),
  posture_class TEXT,
  active_measurement_set_id UUID,
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS measurement_sets (
  id UUID PRIMARY KEY,
  user_id UUID NOT NULL REFERENCES users(id),
  source_type TEXT NOT NULL,
  values_json JSONB NOT NULL,
  ci_json JSONB NOT NULL,
  quality_score NUMERIC(4,3) NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS garments (
  id UUID PRIMARY KEY,
  brand TEXT NOT NULL,
  model_name TEXT,
  category TEXT NOT NULL,
  cut TEXT,
  fabric_json JSONB,
  style_tags TEXT[] DEFAULT '{}',
  data_quality_score NUMERIC(4,3) NOT NULL DEFAULT 0.5
);

CREATE TABLE IF NOT EXISTS garment_variants (
  id UUID PRIMARY KEY,
  garment_id UUID NOT NULL REFERENCES garments(id),
  tagged_size TEXT NOT NULL,
  normalized_size_index NUMERIC(6,3),
  dimensions_cm_json JSONB,
  stretch_class TEXT,
  color TEXT,
  price_cents INTEGER,
  currency TEXT,
  availability TEXT
);

CREATE TABLE IF NOT EXISTS wardrobe_items (
  id UUID PRIMARY KEY,
  user_id UUID NOT NULL REFERENCES users(id),
  garment_variant_id UUID REFERENCES garment_variants(id),
  ownership_status TEXT NOT NULL DEFAULT 'owned',
  wear_count INTEGER NOT NULL DEFAULT 0,
  fit_feel TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS fit_assessments (
  id UUID PRIMARY KEY,
  user_id UUID NOT NULL REFERENCES users(id),
  garment_variant_id UUID NOT NULL REFERENCES garment_variants(id),
  overall_score NUMERIC(5,2) NOT NULL,
  confidence_score NUMERIC(5,2) NOT NULL,
  region_results_json JSONB NOT NULL,
  uncertainty_reasons TEXT[] DEFAULT '{}',
  model_version TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
