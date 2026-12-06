import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it, vi } from 'vitest'
import type { AtlasData, Dataset, Paper, Protocol, ProtocolContext } from './types'

const samplePaper: Paper = {
  work_id: 'work-1',
  paper: 'paper-1',
  citekey: 'paper1',
  display_name: '',
  title: 'Example Benchmark',
  authors: ['Jane Doe'],
  authors_display: 'Jane Doe',
  date: '2026-01-01',
  date_precision: 'day',
  sort_date: '2026-01-01',
  year: 2026,
  publication_role: 'benchmark_paper',
  item_type: 'journalArticle',
  venue: 'Nature Methods',
  doi: '',
  url: '',
  notes: [],
  citation_count: null,
  citation_source: '',
  citation_retrieved_at: '',
  repository_url: '',
  software_version: '',
  source_commit: '',
  software_license: '',
  curation_status: '',
  reviewed_at: '',
  review_trigger: '',
  availability_note: '',
}

const sampleDataset: Dataset = {
  id: 'replogle2022_k562_essential',
  record_kind: 'dataset',
  short_name: 'Replogle K562',
  name: 'Replogle et al. 2022 K562 essential Perturb-seq',
  status: 'canonical',
  source_year: 2022,
  organism_taxonomy_ids: [9606],
  intervention_mechanisms: ['crispri'],
  cell_system: 'K562',
  constituent_dataset_ids: [],
  constituent_scope: '',
  collection_details: '',
  source_urls: ['https://example.org'],
}

function makeProtocol(id: string, overrides: Partial<Protocol>): Protocol {
  return {
    protocol_id: id,
    work_id: 'work-1',
    paper: 'paper-1',
    role: 'benchmark_paper',
    record_type: 'paper',
    coverage: '',
    reporting_tiers: 'main',
    contexts: 'ctx-1',
    datasets: 'replogle2022_k562_essential',
    observed_representation: '',
    predicted_representation: '',
    population: 'pseudobulk',
    centering: 'control-centered',
    reference_population: 'control',
    reference_details: '',
    feature_set: 'deg',
    feature_ranking_basis: 'significance',
    feature_details: '',
    feature_k: '20',
    feature_k_bin: '1-50',
    feature_universe_set: '',
    feature_universe_k: '',
    feature_universe_ranking: '',
    feature_de_definition: '',
    target_gene_policy: 'ordinary',
    target_policy_details: 'Ordinary',
    target_policy_evidence_ids: '',
    target_policy_confidence: 'explicit',
    target_policy_unresolved_reason: '',
    space: 'gene_expression',
    weighting: 'unweighted',
    weight_source: '',
    metric_family: 'centroid',
    metric_reported: id,
    metric_canonical: 'mse',
    wide_display_family: 'mse',
    matrix_column: `col_${id}`,
    confidence: 'explicit',
    evidence_ids: '',
    comparison_axis: 'across_features_per_condition',
    cross_perturbation_group: '',
    cross_perturbation_method: '',
    discrimination_top_k: '',
    de_definition: '',
    code_review_outcome: 'no_verifiable_code',
    code_review_details: '',
    details: '',
    ...overrides,
  }
}

function makeContext(protocolId: string): ProtocolContext {
  return {
    protocol_context_id: `${protocolId}__ctx`,
    protocol_id: protocolId,
    paper: 'paper-1',
    context_id: 'paper-1__ctx',
    dataset: 'replogle2022_k562_essential',
    dataset_reported: 'Replogle K562',
    subset_scope: 'complete',
    subset_details: '',
    intervention_compositions: '[{"genetic":1}]',
    intervention_mechanisms: 'crispri',
    intervention_mechanism_compositions: '',
    target_context_data: 'perturbation_responses_available',
    target_context_combination_component_support: '',
    reporting_tier: 'main',
    evidence_ids: '',
    details: '',
  }
}

const mockProtocols: Protocol[] = [
  makeProtocol('p-var', {
    population: 'gene_var',
    weighting: 'unweighted',
    wide_display_family: 'pearson',
    matrix_column: 'gene_var__gene_expression__control-centered__deg-1-50__target-ordinary__unweighted__pearson',
  }),
  makeProtocol('p-stat-weighted', {
    population: 'gene_other_stat',
    weighting: 'weighted',
    weight_source: 'de_statistic',
    wide_display_family: 'mse',
    matrix_column: 'gene_other_stat__skewness__gene_expression__control-centered__deg-1-50__target-ordinary__weighted-de_statistic__mse',
  }),
  makeProtocol('p-cross-pds', {
    comparison_axis: 'across_conditions',
    cross_perturbation_group: 'perturbation_discrimination',
    cross_perturbation_method: 'predicted_query_rank',
    metric_canonical: 'perturbation_discrimination_score',
    wide_display_family: 'transposed-retrieval-rank-cosine',
    matrix_column: 'pseudobulk__gene_expression__control-centered__deg-1-50__target-ordinary__unweighted__transposed-retrieval-rank-cosine__perturbation_discrimination',
  }),
  makeProtocol('p-cross-rel', {
    comparison_axis: 'across_conditions',
    cross_perturbation_group: 'relational_structure',
    cross_perturbation_method: 'neighborhood_agreement',
    metric_canonical: 'rank_biased_overlap',
    wide_display_family: 'neighborhood-agreement-rbo',
    matrix_column: 'pseudobulk__gene_expression__control-centered__deg-1-50__target-ordinary__unweighted__neighborhood-agreement-rbo__relational_structure',
  }),
]

const mockData: AtlasData = {
  papers: [samplePaper],
  protocols: mockProtocols,
  contexts: mockProtocols.map((p) => makeContext(p.protocol_id)),
  datasets: [sampleDataset],
  manifest: {
    schema_version: 4,
    atlas_version: '0.1.0',
    release_status: 'preview',
    generated_at: '2026-12-06T00:00:00Z',
    source_repository: 'https://github.com/example/atlas',
    source_commit: '0'.repeat(40),
    source_dirty: false,
    counts: {},
  },
}

vi.mock('./useAtlasData', () => ({
  useAtlasData: () => ({ data: mockData, error: null }),
  useAtlasEvidence: () => ({ evidence: [], error: null }),
  useAtlasReportingPipelines: () => ({ reportingPipelines: [], error: null }),
}))

import { AtlasPage } from './AtlasPage'

describe('AtlasPage scope toggle, cross-condition mode filter, and v4 representations', () => {
  it('auto-promotes scope and filters protocols from crossPerturbation and evaluationScope query parameters', () => {
    // Passing crossPerturbation without explicit evaluationScope promotes scope to Cross-condition
    const filteredHtml = renderToStaticMarkup(
      <AtlasPage query="intervention=all&crossPerturbation=Perturbation+Discrimination" />,
    )
    expect(filteredHtml).toContain('aria-pressed="true" class="is-active">Cross-condition</button>')
    expect(filteredHtml).toContain('<summary>Cross-condition mode<span>1</span></summary>')
    expect(filteredHtml).toContain('<strong>1</strong> protocols')
    const matrixMarkup = filteredHtml.slice(filteredHtml.indexOf('class="matrix-shell"'))
    expect(matrixMarkup).toContain('title="Prediction-query retrieval rank (cosine)"')
    expect(matrixMarkup).not.toContain('title="Neighborhood agreement (RBO)"')
  })

  it('renders the promoted Scope segmented toggle and gene_var / gene_other_stat + unweighted / weighted bands in Per-condition mode', () => {
    const html = renderToStaticMarkup(<AtlasPage />)

    // Promoted Comparison scope toggle in .protocol-controls
    expect(html).toContain('aria-label="Comparison scope"')
    expect(html).toContain('aria-pressed="true" class="is-active">Per-condition</button>')
    expect(html).toContain('aria-pressed="false" class="">Cross-condition</button>')
    // Removed from View options select
    expect(html).not.toContain('<span>Comparison scope</span><select')
    // Cross-condition mode filter is omitted in Per-condition view
    expect(html).not.toContain('<summary>Cross-condition mode')

    // Renders VAR, STAT, Unweighted, and Weighted columns
    expect(html).toContain('aria-label="Representation: Gene variance / SD (VAR)"')
    expect(html).toContain('aria-label="Representation: Other gene statistic (STAT)"')
    expect(html).toContain('aria-label="Feature weighting: Unweighted (no feature weights)"')
    expect(html).toContain('aria-label="Feature weighting: Feature-weighted"')
  })

  it('exposes the Cross-condition mode primary filter with readable labels in Cross-condition scope', () => {
    const html = renderToStaticMarkup(<AtlasPage query="evaluationScope=cross-condition" />)

    expect(html).toContain('aria-pressed="true" class="is-active">Cross-condition</button>')
    expect(html).toContain('<summary>Cross-condition mode</summary>')
    expect(html).toContain('Cross-condition mode: Perturbation discrimination / identity retrieval')
    expect(html).toContain('Cross-condition mode: Perturbation relational structure')
  })
})
