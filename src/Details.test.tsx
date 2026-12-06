import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import { CellDetails } from './Details'
import type { Evidence, MatrixCell, Protocol, ProtocolContext, ReportingPipeline } from './types'

function protocol(id: string, title: string, evidenceIds: string): Protocol {
  return {
    protocol_id: id, work_id: 'work-1', paper: 'paper-1', role: 'benchmark_paper',
    record_type: 'paper', coverage: '', reporting_tiers: 'main', contexts: 'context-1',
    datasets: 'dataset-1', observed_representation: '', predicted_representation: '',
    population: 'pseudobulk', centering: 'control-centered', reference_population: 'control',
    reference_details: '', feature_set: 'all', feature_ranking_basis: '', feature_details: '',
    feature_k: '', feature_k_bin: '', feature_universe_set: '', feature_universe_k: '',
    feature_universe_ranking: '', feature_de_definition: '', space: 'gene_expression', weighting: 'unweighted',
    target_gene_policy: 'ordinary', target_policy_details: 'Target treated ordinarily.',
    target_policy_evidence_ids: evidenceIds, target_policy_confidence: 'explicit',
    target_policy_unresolved_reason: '',
    weight_source: '', weight_reference: '', weight_data: '', weight_transform: '',
    metric_family: 'centroid', metric_reported: title, metric_canonical: title.toLowerCase(),
    wide_display_family: title.toLowerCase(),
    matrix_column: 'Shared wide protocol', confidence: 'explicit', evidence_ids: evidenceIds,
    evaluation_sampling: '', comparison_axis: 'across_features_per_condition',
    cross_perturbation_group: '', cross_perturbation_method: '',
    discrimination_top_k: '',
    de_definition: '', code_review_outcome: 'no_verifiable_code', code_review_evidence_ids: '',
    code_review_details: '', details: `${title} description`,
  }
}

function context(id: string, protocolId: string, evidenceIds = ''): ProtocolContext {
  return {
    protocol_context_id: id, protocol_id: protocolId, work_id: 'work-1', paper: 'paper-1',
    role: 'benchmark_paper', context_id: 'context-1', dataset: 'dataset-1',
    dataset_reported: 'Dataset One', dataset_identity_relation: 'canonical',
    dataset_identity_details: '', subset_scope: 'unknown', subset_details: '',
    intervention_compositions: '[{"genetic":1}]', intervention_mechanisms: '',
    intervention_mechanism_compositions: '',
    target_context_data: 'perturbation_responses_available',
    target_context_combination_component_support: '', dose_generalization: '',
    time_generalization: '', composition_reporting: '', split_provenance: '',
    external_training_provenance: '', evaluation_sampling: '',
    reporting_tier: 'main', reporting_tier_evidence_ids: '', reporting_tier_details: '',
    evidence_ids: evidenceIds, details: '',
  }
}

function evidence(
  id: string, excerpt: string, sourceType = 'paper', overrides: Partial<Evidence> = {},
): Evidence {
  return {
    evidence_id: id, work_id: 'work-1', paper: 'paper-1', source_type: sourceType,
    source_url: 'https://example.org/source', document_sha256: '', line_start: '', line_end: '',
    locator: `${sourceType} locator`, excerpt, interpretation: `Interpretation for ${id}`,
    repo_url: '', commit: '', file_path: '', permalink: '', protocol_ids: '', context_ids: '',
    reporting_pipeline_ids: '',
    ...overrides,
  }
}

const cell: MatrixCell = {
  paperId: 'paper-1', wideProtocolId: 'Shared wide protocol',
  protocolIds: ['protocol-a', 'protocol-b'], contextIds: ['context-a', 'context-b'],
}

describe('CellDetails evidence hierarchy', () => {
  it('renders each atomic protocol evidence directly inside its own card', () => {
    const protocols = [
      protocol('protocol-a', 'Protocol A', 'evidence-a;shared-evidence'),
      protocol('protocol-b', 'Protocol B', 'evidence-b;shared-evidence'),
    ]
    const contexts = [context('context-a', 'protocol-a'), context('context-b', 'protocol-b')]
    const evidenceRecords = [
      evidence('evidence-a', 'Only protocol A evidence'),
      evidence('evidence-b', 'Only protocol B evidence', 'supplement'),
      evidence('shared-evidence', 'Shared atomic evidence', 'code'),
    ]

    const html = renderToStaticMarkup(<CellDetails
      cell={cell}
      protocolsById={new Map(protocols.map((item) => [item.protocol_id, item]))}
      contextsById={new Map(contexts.map((item) => [item.protocol_context_id, item]))}
      evidenceById={new Map(evidenceRecords.map((item) => [item.evidence_id, item]))}
    />)

    const protocolA = html.indexOf('Protocol A')
    const protocolAEvidence = html.indexOf('Only protocol A evidence')
    const protocolB = html.indexOf('Protocol B')
    const protocolBEvidence = html.indexOf('Only protocol B evidence')

    expect(protocolA).toBeLessThan(protocolAEvidence)
    expect(protocolAEvidence).toBeLessThan(protocolB)
    expect(protocolB).toBeLessThan(protocolBEvidence)
    expect(html.match(/Shared atomic evidence/g)).toHaveLength(2)
  })

  it('keeps dataset and task evidence outside the atomic protocol cards', () => {
    const protocols = [
      protocol('protocol-a', 'Protocol A', 'evidence-a'),
      protocol('protocol-b', 'Protocol B', 'evidence-b'),
    ]
    const contexts = [
      context('context-a', 'protocol-a', 'context-evidence'),
      context('context-b', 'protocol-b', 'context-evidence'),
    ]
    const evidenceRecords = [
      evidence('evidence-a', 'Only protocol A evidence'),
      evidence('evidence-b', 'Only protocol B evidence'),
      evidence('context-evidence', 'Dataset and task evidence excerpt'),
    ]

    const html = renderToStaticMarkup(<CellDetails
      cell={cell}
      protocolsById={new Map(protocols.map((item) => [item.protocol_id, item]))}
      contextsById={new Map(contexts.map((item) => [item.protocol_context_id, item]))}
      evidenceById={new Map(evidenceRecords.map((item) => [item.evidence_id, item]))}
    />)

    const protocolB = html.indexOf('Protocol B')
    const contextHeading = html.indexOf('Dataset and task evidence')
    const contextEvidence = html.indexOf('Dataset and task evidence excerpt')

    expect(protocolB).toBeLessThan(contextHeading)
    expect(contextHeading).toBeLessThan(contextEvidence)
    expect(html.match(/Dataset and task evidence excerpt/g)).toHaveLength(1)
  })

  it('distinguishes source types and exposes immutable code permalinks', () => {
    const protocolA = protocol(
      'protocol-a', 'Protocol A',
      'paper-evidence;supplement-evidence;source-data-evidence;documentation-evidence;code-evidence',
    )
    const evidenceRecords = [
      evidence('paper-evidence', 'Paper excerpt'),
      evidence('supplement-evidence', 'Supplement excerpt', 'supplement'),
      evidence('source-data-evidence', 'Source data excerpt', 'source_data'),
      evidence('documentation-evidence', 'Documentation excerpt', 'project_documentation'),
      evidence('code-evidence', 'Code excerpt', 'code', {
        permalink: 'https://github.com/example/project/blob/abc123/metrics.py#L10-L20',
        repo_url: 'https://github.com/example/project', commit: 'abc123', file_path: 'metrics.py',
      }),
    ]

    const html = renderToStaticMarkup(<CellDetails
      cell={{ ...cell, protocolIds: ['protocol-a'], contextIds: ['context-a'] }}
      protocolsById={new Map([[protocolA.protocol_id, protocolA]])}
      contextsById={new Map([['context-a', context('context-a', 'protocol-a')]])}
      evidenceById={new Map(evidenceRecords.map((item) => [item.evidence_id, item]))}
    />)

    for (const source of ['paper', 'supplement', 'source-data', 'documentation', 'code']) {
      expect(html).toContain(`evidence-${source}`)
    }
    expect(html).toContain('Immutable code permalink')
    expect(html).toContain('https://github.com/example/project/blob/abc123/metrics.py#L10-L20')
  })

  it('renders controlled protocol values as readable labels', () => {
    const protocolA = protocol('protocol-a', 'rho_fwd (gene space)', '')
    protocolA.metric_canonical = 'relative_l2_error'
    protocolA.feature_set = 'hvg'
    protocolA.feature_k = '3,000 base HVGs + forced targets (3,018–3,142 total)'
    protocolA.feature_ranking_basis = ''
    protocolA.comparison_axis = 'across_conditions_and_features'
    protocolA.cross_perturbation_group = ''
    protocolA.code_review_outcome = 'code_evidence_linked'

    const html = renderToStaticMarkup(<CellDetails
      cell={{ ...cell, protocolIds: ['protocol-a'], contextIds: ['context-a'] }}
      protocolsById={new Map([[protocolA.protocol_id, protocolA]])}
      contextsById={new Map([['context-a', context('context-a', 'protocol-a')]])}
      evidenceById={new Map()}
    />)

    expect(html).toContain('Relative L2 error')
    expect(html).toContain('Reported metric')
    expect(html).toContain('rho_fwd (gene space)')
    expect(html).toContain('Pseudobulk (PBULK)')
    expect(html).toContain('Unweighted (no feature weights)')
    expect(html).toContain('<dt>Centering</dt><dd>Yes</dd>')
    expect(html).toContain('<dt>Reference population</dt><dd>Control population</dd>')
    expect(html).toContain('Highly variable genes (HVGs)')
    expect(html).toContain('Gene expression (GEX)')
    expect(html).toContain('<dt>Comparison axis</dt><dd>Across conditions &amp; features</dd>')
    expect(html).toContain('Cross-condition · Across conditions and features')
    expect(html).not.toContain('<dt>Feature ranking</dt>')
    expect(html).not.toContain('Not applicable')
    expect(html).not.toContain('relative_l2_error')
    expect(html).not.toContain('across_conditions_and_features')
    expect(html).not.toContain('code_evidence_linked')
  })

  it('consolidates feature set, ranking, universe, selection details, and DE definition into one row', () => {
    const deg = protocol('protocol-deg', 'Pearson (top-20 DEGs)', '')
    deg.feature_set = 'deg'
    deg.feature_k = '20'
    deg.feature_ranking_basis = 'significance'
    deg.feature_details = 'observed perturbation-versus-control Scanpy default t-test ranking'
    deg.feature_universe_set = 'hvg'
    deg.feature_universe_k = '2000'
    deg.feature_universe_ranking = 'control_variance'
    deg.feature_de_definition = JSON.stringify({
      method: 't_test',
      reference_population: 'control',
      ranking_basis: 'significance',
    })

    const unknownRankingUniverse = protocol('protocol-reliflow', 'ReliFlow DEG metric', '')
    unknownRankingUniverse.feature_set = 'deg'
    unknownRankingUniverse.feature_ranking_basis = 'effect'
    unknownRankingUniverse.feature_universe_set = 'hvg'
    unknownRankingUniverse.feature_universe_k = '5000'
    unknownRankingUniverse.feature_universe_ranking = 'unknown'

    const html = renderToStaticMarkup(<CellDetails
      cell={{ ...cell, protocolIds: ['protocol-deg', 'protocol-reliflow'], contextIds: ['context-a'] }}
      protocolsById={new Map([deg, unknownRankingUniverse].map((item) => [item.protocol_id, item]))}
      contextsById={new Map([['context-a', context('context-a', 'protocol-deg')]])}
      evidenceById={new Map()}
    />)

    expect(html).toContain(
      'Differentially expressed genes (DEGs) · 20 · Ranked by statistical significance · Within 2,000 HVGs (control variance)',
    )
    expect(html).toContain('observed perturbation-versus-control Scanpy default t-test ranking')
    expect(html).toContain('<summary>DE selection details</summary>')
    expect(html).toContain('Differentially expressed genes (DEGs) · Ranked by effect size · Within 5,000 HVGs')
    expect(html).not.toContain('Within 5,000 HVGs (unknown)')
    expect(html).not.toContain('<dt>Feature selection</dt>')
    expect(html).not.toContain('<dt>Feature ranking</dt>')
    expect(html).not.toContain('Feature-selection DE definition')

    const featureSetIndex = html.indexOf('<dt>Feature set</dt>')
    const deDetailsIndex = html.indexOf('<summary>DE selection details</summary>')
    const targetPolicyIndex = html.indexOf('<dt>Target-gene policy</dt>')
    expect(featureSetIndex).toBeLessThan(deDetailsIndex)
    expect(deDetailsIndex).toBeLessThan(targetPolicyIndex)
  })

  it('renders representation steps without raw identifiers or JSON fragments', () => {
    const protocolA = protocol('protocol-a', 'Sinkhorn divergence', '')
    const representation = JSON.stringify({
      input_state: { population: 'single_cell', space: 'gene_expression', expression_scale: 'counts' },
      steps: [
        {
          operation: 'normalize_counts', method: 'total_count',
          target: { strategy: 'fixed', value: 10000 }, evidence: ['preprocessing'],
        },
        { operation: 'log_transform', base: 'e', pseudocount: 1, evidence: ['preprocessing'] },
        { operation: 'embed', target_space: 'pca', method: 'pca', fit_scope: 'controls_only' },
      ],
      output: { population: 'single_cell', space: 'pca' },
      details: 'library-size-10000 + log1p + 8192 HVGs',
    })
    protocolA.observed_representation = representation
    protocolA.predicted_representation = representation

    const html = renderToStaticMarkup(<CellDetails
      cell={{ ...cell, protocolIds: ['protocol-a'], contextIds: ['context-a'] }}
      protocolsById={new Map([[protocolA.protocol_id, protocolA]])}
      contextsById={new Map([['context-a', context('context-a', 'protocol-a')]])}
      evidenceById={new Map()}
    />)

    expect(html).toContain('Method</span><span>Total count')
    expect(html).toContain('Fixed at 10,000 counts per cell')
    expect(html).toContain('Natural logarithm (e)')
    expect(html).toContain('Counts were normalized to 10,000 per cell and transformed with log(1 + x); 8,192 highly variable genes were retained.')
    expect(html).not.toContain('{&quot;strategy&quot;')
    expect(html).not.toContain('total_count')
    expect(html).not.toContain('library-size-10000 + log1p')
  })

  it('shows Centering as No when uncentered while preserving the reference population and details', () => {
    const protocolA = protocol('protocol-a', 'Wilcoxon overlap', '')
    protocolA.population = 'differential_expression'
    protocolA.centering = 'uncentered'
    protocolA.reference_population = 'control'
    protocolA.reference_details = 'Non-targeting control cells'

    const html = renderToStaticMarkup(<CellDetails
      cell={{ ...cell, protocolIds: ['protocol-a'], contextIds: ['context-a'] }}
      protocolsById={new Map([[protocolA.protocol_id, protocolA]])}
      contextsById={new Map([['context-a', context('context-a', 'protocol-a')]])}
      evidenceById={new Map()}
    />)

    expect(html).toContain('<dt>Centering</dt><dd>No</dd>')
    expect(html).toContain('<dt>Reference population</dt><dd>Control population</dd>')
    expect(html).toContain('<dt>Reference details</dt><dd>Non-targeting control cells</dd>')
  })

  it('renders a compact target-gene policy headline with collapsible policy details', () => {
    const resolved = protocol('protocol-a', 'Resolved metric', '')
    resolved.target_gene_policy = 'exclude_own_target'
    resolved.target_policy_exclusion_stage = 'before_feature_selection'
    resolved.target_policy_backfill = 'yes'
    resolved.target_policy_details = 'Query target removed before top-20 DEG selection.'
    resolved.target_policy_confidence = 'code_backed'

    const afterNoBackfill = protocol('protocol-d', 'After exclusion metric', '')
    afterNoBackfill.target_gene_policy = 'exclude_own_target'
    afterNoBackfill.target_policy_exclusion_stage = 'after_feature_selection'
    afterNoBackfill.target_policy_backfill = 'no'
    afterNoBackfill.target_policy_details = 'Top-20 panel truncated first, then own target removed.'
    afterNoBackfill.target_policy_confidence = 'code_backed'

    const allGenes = protocol('protocol-e', 'All-genes exclusion metric', '')
    allGenes.target_gene_policy = 'exclude_own_target'
    allGenes.target_policy_exclusion_stage = 'not_applicable'
    allGenes.target_policy_backfill = 'not_applicable'
    allGenes.target_policy_details = 'All genes scored except own target.'
    allGenes.target_policy_confidence = 'code_backed'

    const unspecified = protocol('protocol-b', 'Unspecified metric', '')
    unspecified.target_gene_policy = 'unspecified'
    unspecified.target_policy_details = 'The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.'
    unspecified.target_policy_confidence = 'uncertain'
    unspecified.target_policy_unresolved_reason = 'No pinned implementation or primary-source statement establishes target handling.'

    const notApplicable = protocol('protocol-c', 'Chemical metric', '')
    notApplicable.target_gene_policy = 'not_applicable'
    notApplicable.target_policy_details = ''
    notApplicable.target_policy_confidence = 'explicit'

    const html = renderToStaticMarkup(<CellDetails
      cell={{ ...cell, protocolIds: ['protocol-a', 'protocol-d', 'protocol-e', 'protocol-b', 'protocol-c'], contextIds: ['context-a'] }}
      protocolsById={new Map([resolved, afterNoBackfill, allGenes, unspecified, notApplicable].map((item) => [item.protocol_id, item]))}
      contextsById={new Map([['context-a', context('context-a', 'protocol-a')]])}
      evidenceById={new Map()}
    />)

    expect(html).toContain(
      '<dt>Target-gene policy</dt><dd>Own target excluded · Excluded before feature selection · Backfilled to preserve K</dd>',
    )
    expect(html).toContain(
      '<dt>Target-gene policy</dt><dd>Own target excluded · Excluded after feature selection · No backfill (panel shrinks)</dd>',
    )
    expect(html).toContain('<dt>Target-gene policy</dt><dd>Own target excluded</dd>')
    expect(html).toContain('<dt>Target-gene policy</dt><dd>Unspecified</dd>')
    expect(html).toContain('<dt>Target-gene policy</dt><dd>No gene target applies</dd>')
    expect(html).toContain('<summary>Target-gene policy details</summary>')
    expect(html).toContain('Query target removed before top-20 DEG selection.')
    expect(html).toContain('No pinned implementation or primary-source statement')
    expect(html).not.toContain('before_feature_selection')
    expect(html).not.toContain('after_feature_selection')
    expect(html).not.toContain('not_applicable')
    expect(html).not.toContain('Unspecified · uncertain')
    expect(html).not.toContain('Own target excluded · code_backed')
  })

  it('renders per-protocol contexts, reporting pipelines, humanized DE/representation tokens, and code headers', () => {
    const proto = protocol('protocol-a', 'Weighted MAE', 'ev-proto')
    proto.weighting = 'weighted'
    proto.weight_source = 'de_statistic'
    proto.weight_data = 'observed'
    proto.weight_transform = 'limma moderated t capped and normalized'
    proto.cross_perturbation_group = 'perturbation_discrimination'
    proto.cross_perturbation_method = 'predicted_query_rank'
    proto.discrimination_distance_metric = 'l1_distance'
    proto.discrimination_candidate_pool = 'held_out_only'
    proto.discrimination_tie_handling = 'ordinal'
    proto.discrimination_rank_denominator = 'n'
    proto.observed_representation = JSON.stringify({
      steps: [
        { operation: 'normalize_counts', target: { strategy: 'median' } },
        { operation: 'normalize_counts', method: 'total_count', target: { strategy: 'unknown', value: null } },
        { operation: 'normalize_counts', method: 'total_count', target: { strategy: 'other', value: null } },
        { operation: 'compute_differential_expression', definition: 'protocol_de_definition' },
      ],
      output: { population: 'differential_expression', space: 'gene_expression' },
      pipeline_completeness: 'partial',
    })
    proto.predicted_representation = proto.observed_representation
    proto.de_definition = JSON.stringify({
      method: 't_test',
      thresholds: [],
      operator: 'lt',
    })

    const ctx = context('context-a', 'protocol-a')
    ctx.subset_details = 'Highest dose only'
    ctx.intervention_mechanisms = 'crispri;small_molecule'

    const pipeline: ReportingPipeline = {
      reporting_pipeline_id: 'paper-1__final_score',
      paper: 'paper-1',
      label: 'Official leaderboard composite',
      input_protocol_ids: 'protocol-a',
      status: 'reported',
      steps: JSON.stringify([{ step_type: 'baseline_normalization', reference: 'training_mean' }]),
      step_summary: 'Baseline ratio vs training mean',
      confidence: 'explicit',
      evidence_ids: 'ev-pipeline-only',
      details: 'Log2 baseline ratio capped at 5.',
    }

    const evProto = evidence('ev-proto', 'Code excerpt', 'code', {
      file_path: 'metrics.py',
      locator: 'code cell 4',
      permalink: 'https://github.com/example/repo/blob/abc/metrics.py#L1-L5',
    })
    const evPipeline = evidence('ev-pipeline-only', 'Composite score excerpt', 'project_documentation')

    const html = renderToStaticMarkup(<CellDetails
      cell={{ ...cell, protocolIds: ['protocol-a'], contextIds: ['context-a'] }}
      protocolsById={new Map([[proto.protocol_id, proto]])}
      contextsById={new Map([[ctx.protocol_context_id, ctx]])}
      evidenceById={new Map([[evProto.evidence_id, evProto], [evPipeline.evidence_id, evPipeline]])}
      datasetNamesById={new Map([['dataset-1', 'Replogle K562']])}
      reportingPipelinesByProtocolId={new Map([['protocol-a', [pipeline]]])}
    />)

    expect(html).toContain('Datasets &amp; contexts')
    expect(html).toContain('Replogle K562')
    expect(html).toContain('CRISPRi, Small molecule')
    expect(html).toContain('Highest dose only')
    expect(html).toContain('Score transformation &amp; reporting (1)')
    expect(html).toContain('Official leaderboard composite')
    expect(html).toContain('Composite score excerpt')
    expect(html).toContain('Median total counts per cell')
    expect(html).toContain('Unknown target total')
    expect(html).toContain('Other target total')
    expect(html).not.toContain('Not specified')
    expect(html).toContain('See evaluated DE definition below')
    expect(html).toContain('<dt>Thresholds</dt><dd>None</dd>')
    expect(html).toContain('<dt>Operator</dt><dd>&lt;</dd>')
    expect(html).toContain('(partial)')
    expect(html).toContain('metrics.py · code cell 4')
    expect(html).toContain('Feature-weighted · Differential-expression statistic')
    expect(html).toContain('Perturbation discrimination / identity retrieval · Predicted-query rank')
    expect(html).toContain('Distance: L1 (Manhattan)')
    expect(html).toContain('Pool: Held-out only')
    expect(html).toContain('Ties: Ordinal')
    expect(html).toContain('Denominator: N')
  })

  it('renders a readable paper-code discrepancy callout only when present', () => {
    const discrepant = protocol('protocol-a', 'Macro AUROC', 'paper-ev;code-ev')
    discrepant.code_review_outcome = 'code_evidence_linked'
    discrepant.code_review_has_discrepancy = 'true'
    discrepant.code_review_discrepancy_kinds = 'aggregation_axis_mismatch;formula_bug'
    discrepant.code_review_discrepancy_ranking_impact = 'changes_rankings'
    discrepant.code_review_discrepancy_evidence_ids = 'paper-ev;code-ev'
    discrepant.code_review_discrepancy_summary = 'Paper states per-gene macro-AUROC, but pinned code pools all pairs globally.'

    const clean = protocol('protocol-b', 'Clean MSE', 'paper-ev')
    clean.code_review_outcome = 'code_evidence_linked'
    clean.code_review_has_discrepancy = 'false'

    const evPaper = evidence('paper-ev', 'Paper excerpt', 'paper', { locator: 'Methods, Section 3' })
    const evCode = evidence('code-ev', 'Code excerpt', 'code', {
      file_path: 'eval.py',
      permalink: 'https://github.com/example/repo/blob/0123456789abcdef0123456789abcdef01234567/eval.py#L10-L20',
    })

    const htmlWith = renderToStaticMarkup(<CellDetails
      cell={{ ...cell, protocolIds: ['protocol-a'], contextIds: ['context-a'] }}
      protocolsById={new Map([[discrepant.protocol_id, discrepant]])}
      contextsById={new Map([['context-a', context('context-a', 'protocol-a')]])}
      evidenceById={new Map([[evPaper.evidence_id, evPaper], [evCode.evidence_id, evCode]])}
    />)

    expect(htmlWith).toContain('Paper–code discrepancy')
    expect(htmlWith).toContain('Aggregation-axis mismatch')
    expect(htmlWith).toContain('Formula bug')
    expect(htmlWith).toContain('May change model rankings')
    expect(htmlWith).toContain('Paper states per-gene macro-AUROC, but pinned code pools all pairs globally.')
    expect(htmlWith).toContain('Methods, Section 3')
    expect(htmlWith).toContain('eval.py')
    expect(htmlWith).not.toContain('aggregation_axis_mismatch')
    expect(htmlWith).not.toContain('formula_bug')
    expect(htmlWith).not.toContain('changes_rankings')

    const htmlWithout = renderToStaticMarkup(<CellDetails
      cell={{ ...cell, protocolIds: ['protocol-b'], contextIds: ['context-b'] }}
      protocolsById={new Map([[clean.protocol_id, clean]])}
      contextsById={new Map([['context-b', context('context-b', 'protocol-b')]])}
      evidenceById={new Map([[evPaper.evidence_id, evPaper]])}
    />)

    expect(htmlWithout).not.toContain('discrepancy-callout')
    expect(htmlWithout).not.toContain('Paper–code discrepancy')
  })

  it('renders structured reference construction qualifiers, collapsible details, and additive single perturbations', () => {
    const splitProto = protocol('protocol-a', 'Split Pearson delta', 'ev-code')
    splitProto.reference_population = 'control'
    splitProto.reference_matching_policy = 'matched'
    splitProto.reference_matching_factors = 'plate;cell_line'
    splitProto.reference_pairing = 'split_observed'
    splitProto.reference_sampling = 'fixed_count'
    splitProto.reference_sample_size = '500'
    splitProto.reference_details = 'Disjoint random halves of plate- and cell-line-matched DMSO controls.'
    splitProto.reference_construction_evidence_ids = 'ev-code'

    const additiveProto = protocol('protocol-b', 'Non-additive residual', '')
    additiveProto.reference_population = 'additive_single_perturbations'
    additiveProto.reference_matching_policy = 'unspecified'
    additiveProto.reference_pairing = 'separate_predicted'
    additiveProto.reference_details = 'Additive expectation xa + xb - c from constituent singletons.'
    additiveProto.reference_construction_unresolved_reason = 'Matching strata not stated.'

    const evCode = evidence('ev-code', 'Split-half control code', 'code', {
      file_path: 'eval/controls.py',
      permalink: 'https://github.com/example/repo/blob/0123456789abcdef0123456789abcdef01234567/eval/controls.py#L1-L20',
    })

    const html = renderToStaticMarkup(<CellDetails
      cell={{ ...cell, protocolIds: ['protocol-a', 'protocol-b'], contextIds: ['context-a'] }}
      protocolsById={new Map([[splitProto.protocol_id, splitProto], [additiveProto.protocol_id, additiveProto]])}
      contextsById={new Map([['context-a', context('context-a', 'protocol-a')]])}
      evidenceById={new Map([[evCode.evidence_id, evCode]])}
    />)

    expect(html).toContain(
      '<dt>Reference population</dt><dd>Control population · Matched (plate, cell line) · Split observed · 500 sampled cells</dd>',
    )
    expect(html).toContain(
      '<dt>Reference population</dt><dd>Additive single perturbations · Matching unspecified · Separate predicted</dd>',
    )
    expect(html).toContain('<summary>Reference construction details</summary>')
    expect(html).toContain('Disjoint random halves of plate- and cell-line-matched DMSO controls.')
    expect(html).toContain('Matching strata not stated.')
    expect(html).toContain('eval/controls.py')
    expect(html).not.toContain('split_observed')
    expect(html).not.toContain('additive_single_perturbations')
  })

  it('surfaces representation input_state and observed-vs-predicted reference asymmetry', () => {
    const protocolA = protocol('protocol-a', 'Pearson delta', '')
    protocolA.observed_representation = JSON.stringify({
      input_state: { population: 'single_cell', space: 'gene_expression', expression_scale: 'counts' },
      steps: [
        { operation: 'mean_expression_across_cells' },
        { operation: 'subtract_reference', reference_population: 'control' },
      ],
      output: { population: 'pseudobulk', space: 'gene_expression' },
      pipeline_completeness: 'complete',
    })
    protocolA.predicted_representation = JSON.stringify({
      input_state: {
        population: 'pseudobulk',
        space: 'gene_expression',
        expression_scale: 'log_expression',
        reference_population: 'control',
      },
      steps: [],
      output: { population: 'pseudobulk', space: 'gene_expression' },
      pipeline_completeness: 'partial',
      details: 'Model directly outputs control-relative log-expression deltas.',
    })

    const html = renderToStaticMarkup(<CellDetails
      cell={{ ...cell, protocolIds: ['protocol-a'], contextIds: ['context-a'] }}
      protocolsById={new Map([[protocolA.protocol_id, protocolA]])}
      contextsById={new Map([['context-a', context('context-a', 'protocol-a')]])}
      evidenceById={new Map()}
    />)

    expect(html).toContain('Input-reference asymmetry:')
    expect(html).toContain('observed starts as uncentered input, raw counts; predicted enters already referenced to control, log-transformed expression.')
    expect(html).toContain('Starting input</span><span>SC · GEX · Raw counts')
    expect(html).toContain('Starting input</span><span>PBULK · GEX · Log-transformed expression')
    expect(html).toContain('Already referenced to control')
    expect(html).not.toContain('log_expression')
  })

  it('collapses long per-protocol dataset & context lists behind an expand button', () => {
    const protocolA = protocol('protocol-a', 'Pearson', '')
    const contexts = Array.from({ length: 5 }, (_, index) => ({
      ...context(`context-${index + 1}`, 'protocol-a'),
      dataset: `dataset-${index + 1}`,
      dataset_reported: `Dataset ${index + 1}`,
    }))
    const html = renderToStaticMarkup(<CellDetails
      cell={{ ...cell, protocolIds: ['protocol-a'], contextIds: contexts.map((item) => item.protocol_context_id) }}
      protocolsById={new Map([[protocolA.protocol_id, protocolA]])}
      contextsById={new Map(contexts.map((item) => [item.protocol_context_id, item]))}
      evidenceById={new Map()}
    />)

    expect(html).toContain('Dataset 1')
    expect(html).toContain('Dataset 3')
    expect(html).not.toContain('Dataset 4')
    expect(html).toContain('Show all 5 (+2 more)')
  })

  it('surfaces DE target_class as Target polarity and discrimination_top_k as Top-K cutoff', () => {
    const upProto = protocol('protocol-up', 'Up F1', '')
    upProto.population = 'differential_expression'
    upProto.metric_family = 'differential_expression'
    upProto.metric_canonical = 'f1'
    upProto.wide_display_family = 'f1'
    upProto.de_definition = JSON.stringify({
      evaluated_object: 'signed_classes',
      target_class: 'up',
      method: 'wilcoxon_mann_whitney',
      multiple_testing: 'benjamini_hochberg',
      evidence_basis: 'adjusted_p_value',
      applies_to: 'both',
      thresholds: [],
    })

    const downProto = protocol('protocol-down', 'Down Recall', '')
    downProto.population = 'differential_expression'
    downProto.metric_family = 'differential_expression'
    downProto.metric_canonical = 'recall'
    downProto.wide_display_family = 'recall'
    downProto.de_definition = JSON.stringify({
      evaluated_object: 'signed_classes',
      target_class: 'down',
      method: 't_test',
      multiple_testing: 'benjamini_hochberg',
      evidence_basis: 'adjusted_p_value',
      applies_to: 'both',
      thresholds: [],
    })

    const unchangedProto = protocol('protocol-unchanged', 'Not-DE Precision', '')
    unchangedProto.population = 'differential_expression'
    unchangedProto.metric_family = 'differential_expression'
    unchangedProto.metric_canonical = 'precision'
    unchangedProto.wide_display_family = 'precision'
    unchangedProto.de_definition = JSON.stringify({
      evaluated_object: 'signed_classes',
      target_class: 'unchanged',
      method: 'effect_size_only',
      multiple_testing: 'not_applicable',
      evidence_basis: 'effect_size',
      applies_to: 'both',
      thresholds: [],
    })

    const topkProto = protocol('protocol-topk', 'Top-5 retrieval accuracy', '')
    topkProto.metric_canonical = 'topk_retrieval_accuracy'
    topkProto.wide_display_family = 'transposed-retrieval-top5-mse'
    topkProto.cross_perturbation_group = 'perturbation_discrimination'
    topkProto.cross_perturbation_method = 'predicted_query_rank'
    topkProto.discrimination_distance_metric = 'l2_distance'
    topkProto.discrimination_top_k = '5'
    topkProto.discrimination_candidate_pool = 'held_out_only'
    topkProto.discrimination_tie_handling = 'ordinal'
    topkProto.discrimination_rank_denominator = 'not_applicable'

    const html = renderToStaticMarkup(<CellDetails
      cell={{
        ...cell,
        protocolIds: ['protocol-up', 'protocol-down', 'protocol-unchanged', 'protocol-topk'],
        contextIds: ['context-a'],
      }}
      protocolsById={new Map(
        [upProto, downProto, unchangedProto, topkProto].map((item) => [item.protocol_id, item]),
      )}
      contextsById={new Map([['context-a', context('context-a', 'protocol-up')]])}
      evidenceById={new Map()}
    />)

    expect(html).toContain('<dt>Target polarity</dt><dd>Up-regulated</dd>')
    expect(html).toContain('<dt>Target polarity</dt><dd>Down-regulated</dd>')
    expect(html).toContain('<dt>Target polarity</dt><dd>Unchanged</dd>')
    expect(html).not.toContain('<dt>Target Class</dt>')
    expect(html).toContain('<dt>Top-K cutoff</dt><dd>Top-5</dd>')
  })

  it('surfaces Gene statistic when compute_gene_other_stat is present and formats gene_var cleanly', () => {
    const statProto = protocol('protocol-skew', 'Skewness MSE', '')
    statProto.population = 'gene_other_stat'
    statProto.metric_canonical = 'mse'
    statProto.wide_display_family = 'mse'
    const rep = JSON.stringify({
      input_state: { population: 'single_cell', space: 'gene_expression', expression_scale: 'log_expression' },
      steps: [{ operation: 'compute_gene_other_stat', statistic: 'excess_kurtosis' }],
      output: { population: 'gene_other_stat', space: 'gene_expression' },
      pipeline_completeness: 'complete',
    })
    statProto.observed_representation = rep
    statProto.predicted_representation = rep

    const varProto = protocol('protocol-var', 'Gene SD Pearson', '')
    varProto.population = 'gene_var'

    const pipeline: ReportingPipeline = {
      reporting_pipeline_id: 'paper-1__weighted_agg',
      paper: 'paper-1',
      label: 'Cell-weighted perturbation average',
      input_protocol_ids: 'protocol-skew',
      status: 'encoded',
      steps: JSON.stringify([
        { operation: 'aggregation', unit: 'perturbation', function: 'weighted_mean', weight_source: 'cell_count' },
      ]),
      step_summary: 'aggregate:perturbation:weighted_mean[cell_count]',
      confidence: 'code_backed',
      evidence_ids: '',
      details: '',
    }

    const html = renderToStaticMarkup(<CellDetails
      cell={{ ...cell, protocolIds: ['protocol-skew', 'protocol-var'], contextIds: ['context-a'] }}
      protocolsById={new Map([[statProto.protocol_id, statProto], [varProto.protocol_id, varProto]])}
      contextsById={new Map([['context-a', context('context-a', 'protocol-skew')]])}
      evidenceById={new Map()}
      reportingPipelinesByProtocolId={new Map([['protocol-skew', [pipeline]]])}
    />)

    expect(html).toContain('<dt>Representation</dt><dd>Other gene statistic (STAT)</dd>')
    expect(html).toContain('<dt>Gene statistic</dt><dd>Sample excess kurtosis</dd>')
    expect(html).toContain('Compute other per-gene statistic')
    expect(html).toContain('Sample excess kurtosis')
    expect(html).toContain('<dt>Representation</dt><dd>Gene variance / SD (VAR)</dd>')
    expect(html).toContain('Observed cell count')
    expect(html).not.toContain('excess_kurtosis')
    expect(html).not.toContain('gene_other_stat')
  })
})
