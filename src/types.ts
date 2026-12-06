export type PublicationRole = 'benchmark_paper' | 'model_paper' | 'model_release' | 'competition'
export type ReportingTier = 'main' | 'main_and_supplementary' | 'supplementary'

export interface Paper {
  work_id: string
  paper: string
  citekey: string
  display_name: string
  title: string
  authors: string[]
  authors_display: string
  date: string
  date_precision: string
  sort_date: string
  year: number | null
  publication_role: PublicationRole
  item_type: string
  venue: string
  doi: string
  url: string
  notes: string[]
  citation_count: number | null
  citation_source: string
  citation_retrieved_at: string
  repository_url: string
  software_version: string
  source_commit: string
  software_license: string
  curation_status: string
  reviewed_at: string
  review_trigger: string
  availability_note: string
}

export interface Protocol {
  protocol_id: string
  work_id?: string
  paper: string
  role?: PublicationRole
  population: string
  centering: string
  record_type?: string
  coverage: string
  reporting_tiers?: string
  contexts?: string
  datasets?: string
  observed_representation: string
  predicted_representation: string
  reference_population: string
  reference_matching_policy?: string
  reference_matching_factors?: string
  reference_pairing?: string
  reference_sampling?: string
  reference_sample_size?: string
  reference_details: string
  reference_construction_confidence?: string
  reference_construction_evidence_ids?: string
  reference_construction_unresolved_reason?: string
  feature_set: string
  feature_ranking_basis: string
  feature_details: string
  feature_k: string
  feature_k_bin: string
  feature_universe_set: string
  feature_universe_k: string
  feature_universe_ranking: string
  feature_de_definition: string
  target_gene_policy: string
  target_policy_exclusion_stage?: string
  target_policy_backfill?: string
  target_policy_details?: string
  target_policy_evidence_ids?: string
  target_policy_confidence?: string
  target_policy_unresolved_reason?: string
  cell_sample_size_policy?: string
  cell_sample_size_n?: string
  cell_sample_size_equal_guaranteed?: string
  cell_sample_size_details?: string
  cell_sample_size_evidence_ids?: string
  cell_sample_size_confidence?: string
  cell_sample_size_unresolved_reason?: string
  space: string
  space_method?: string
  weighting: string
  weight_source: string
  weight_reference?: string
  weight_data?: string
  weight_transform?: string
  metric_family: string
  metric_reported: string
  metric_canonical: string
  wide_display_family: string
  matrix_column: string
  confidence: string
  evidence_ids: string
  evaluation_sampling?: string
  comparison_axis?: string
  cross_perturbation_group: string
  cross_perturbation_method?: string
  discrimination_distance_metric?: string
  discrimination_top_k: string
  discrimination_candidate_pool?: string
  discrimination_tie_handling?: string
  discrimination_rank_denominator?: string
  discrimination_details?: string
  de_definition: string
  code_review_outcome: string
  code_review_evidence_ids?: string
  code_review_details: string
  code_review_has_discrepancy?: string
  code_review_discrepancy_kinds?: string
  code_review_discrepancy_ranking_impact?: string
  code_review_discrepancy_evidence_ids?: string
  code_review_discrepancy_summary?: string
  details: string
  [key: string]: string | undefined
}

export interface ProtocolContext {
  protocol_context_id: string
  protocol_id: string
  work_id?: string
  paper: string
  role?: PublicationRole
  context_id?: string
  dataset: string
  dataset_reported?: string
  dataset_identity_relation?: string
  dataset_identity_details?: string
  subset_scope?: string
  subset_details?: string
  intervention_compositions: string
  intervention_mechanisms?: string
  intervention_mechanism_compositions?: string
  target_context_data: string
  target_context_combination_component_support?: string
  dose_generalization?: string
  time_generalization?: string
  composition_reporting?: string
  split_provenance?: string
  external_training_provenance?: string
  evaluation_sampling?: string
  reporting_tier: string
  reporting_tier_evidence_ids?: string
  reporting_tier_details?: string
  evidence_ids: string
  details?: string
}

export interface Evidence {
  evidence_id: string
  work_id?: string
  paper?: string
  source_type: string
  source_url: string
  document_sha256?: string
  line_start?: string
  line_end?: string
  locator: string
  excerpt: string
  interpretation: string
  repo_url?: string
  commit: string
  file_path: string
  permalink: string
  protocol_ids?: string
  context_ids?: string
  reporting_pipeline_ids?: string
  [key: string]: string | undefined
}

export interface ReportingPipeline {
  reporting_pipeline_id: string
  work_id?: string
  paper: string
  record_type?: string
  role?: PublicationRole
  label: string
  input_protocol_ids: string
  status: string
  steps: string
  step_summary: string
  confidence: string
  evidence_ids: string
  details: string
}

export interface Dataset {
  id: string
  record_kind: 'dataset' | 'collection'
  short_name: string
  name: string
  status: 'canonical' | 'provisional'
  source_year: number | null
  organism_taxonomy_ids: number[]
  intervention_mechanisms: string[]
  cell_system: string
  constituent_dataset_ids: string[]
  constituent_scope: '' | 'complete' | 'partial'
  collection_details: string
  source_urls: string[]
}

export interface Manifest {
  schema_version: number
  atlas_version: string
  release_status: string
  generated_at: string
  source_repository: string
  source_commit: string
  source_dirty: boolean
  counts: Record<string, number>
}

export interface AtlasData {
  papers: Paper[]
  protocols: Protocol[]
  contexts: ProtocolContext[]
  datasets: Dataset[]
  manifest: Manifest
}

export interface WideProtocol {
  id: string
  metricFamily: string
  metric: string
  population: string
  referencePopulation: string
  featureSet: string
  targetPolicy: string
  size: string
  space: string
  weighting: string
  deObject: string
  crossPerturbation: string
  prevalence: number
}

export interface MatrixCell {
  paperId: string
  wideProtocolId: string
  protocolIds: string[]
  contextIds: string[]
}

