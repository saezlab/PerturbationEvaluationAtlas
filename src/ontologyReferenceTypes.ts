export interface OntologyEntityRelationship {
  target: string
  label: string
}

export interface OntologyEntityField {
  name: string
  type: string
  vocabulary_id: string | null
  description: string
}

export interface OntologyEntitySpec {
  id: string
  name: string
  layer: string
  parent: string | null
  cardinality: string
  summary: string
  record_count: number
  rationale: string[]
  relationships: OntologyEntityRelationship[]
  fields: OntologyEntityField[]
}

export interface MatrixBandValue {
  value: string
  compact_label: string
  expanded_label: string
  source_rule: string
  definition: string
  is_collapsed: boolean
  protocol_count: number
  paper_count: number
  atlas_filter_value: string
}

export interface MatrixBandMapping {
  key: string
  label: string
  source_field: string
  vocabulary_id: string | null
  projection_kind: 'direct' | 'many_to_one'
  projection_badge: string
  atlas_filter_key: string | null
  palette_key: string | null
  framework_page: string | null
  derivation: string
  grouping_note: string
  values: MatrixBandValue[]
}

export interface VocabularyTerm {
  value: string
  compact_label: string
  expanded_label: string
  definition: string
  item_count: number
  paper_count: number
  observed_count?: number | null
  predicted_count?: number | null
  atlas_filter_value: string | null
  framework_page: string | null
}

export interface VocabularyGroup {
  id: string
  title: string
  entity_id: string
  field_path: string
  matrix_band_key: string | null
  atlas_filter_key: string | null
  palette_key: string | null
  framework_page: string | null
  description: string
  count_unit: 'sources' | 'datasets' | 'protocols' | 'contexts' | 'pipelines' | 'evidence records' | 'records'
  values: VocabularyTerm[]
}

export type MetricScopeKind = 'within_or_general' | 'cross_perturbation'

export interface CanonicalMetricEntry {
  id: string
  label: string
  definition: string
  default_orientation: string
  scope_kind: MetricScopeKind
  wide_display_derivation: 'registry' | 'perturbation_discrimination'
  wide_display_families: string[]
  protocol_count: number
  paper_count: number
  per_condition_protocol_count: number
  per_condition_paper_count: number
  cross_condition_protocol_count: number
  cross_condition_paper_count: number
  cross_condition_modes: string[]
  cross_perturbation_only: boolean
  reported_names: string[]
  framework_page: string | null
}

export interface WideDisplayFamilyEntry {
  id: string
  label: string
  scope_kind: MetricScopeKind
  framework_page: string | null
  canonical_metrics: string[]
  protocol_count: number
  paper_count: number
  per_condition_protocol_count: number
  per_condition_paper_count: number
  cross_condition_protocol_count: number
  cross_condition_paper_count: number
  cross_condition_modes: string[]
  cross_perturbation_only: boolean
}

export interface MetricHierarchyData {
  wide_display_families: WideDisplayFamilyEntry[]
  canonical_metrics: CanonicalMetricEntry[]
}

export interface ExampleReportingPipeline {
  id: string
  label: string
  status: string
  step_summary: string
}

export interface OntologyExampleRecord {
  id: string
  title: string
  subtitle: string
  why_notable: string
  paper: string
  paper_title: string
  paper_year: number | null
  protocol_id: string
  metric_reported: string
  metric_canonical: string
  wide_display_family: string
  yaml_snippet: string
  matrix_bands: Record<string, string>
  reporting_pipelines: ExampleReportingPipeline[]
  atlas_link: string
}

export interface OntologyReferenceData {
  schema_version: number
  generated_at: string
  summary: {
    entities: number
    vocabulary_groups: number
    vocabulary_terms: number
    matrix_bands?: number
    reported_metric_names: number
    canonical_metrics: number
    wide_display_families: number
  }
  entities: OntologyEntitySpec[]
  matrix_bands: MatrixBandMapping[]
  vocabularies: VocabularyGroup[]
  metric_hierarchy: MetricHierarchyData
  examples: OntologyExampleRecord[]
}
