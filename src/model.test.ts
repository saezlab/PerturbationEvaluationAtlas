import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { describe, expect, it } from 'vitest'
import {
  availableInterventionKeys, bandValueDescription, bandValueExpandedLabel, bandValueLabel, buildCells,
  compareBandValues, DEFAULT_REPORTING_TIER, displayToken, eligibleDatasets,
  eligibleDatasetsForInterventions, formatCoverageNote, hasProtocolDisplayLabel, itemTypeLabel,
  MATRIX_BAND_ORDER, matrixPaperLabel, MIN_DATASET_PAPERS, POPULATION_REPRESENTATION_ORDER,
  protocolValueLabel, sortPapers, sortWideProtocols, interventionLabel, targetContextDataLabel,
  tierMatches, visibleIdentity, visiblePublicationRole, wideProtocol, wideProtocolTitle,
} from './model'
import type { Dataset, Paper, Protocol, ProtocolContext, WideProtocol } from './types'

function protocol(overrides: Partial<Protocol> = {}): Protocol {
  return {
    protocol_id: 'protocol-1', work_id: 'work-1', paper: 'paper-1', role: 'model_paper',
    record_type: 'paper', coverage: '', reporting_tiers: 'main', contexts: 'context-1',
    datasets: 'dataset-1', observed_representation: '', predicted_representation: '',
    population: 'pseudobulk', centering: 'control-centered', reference_population: 'control',
    reference_details: '', feature_set: 'deg', feature_ranking_basis: 'effect', feature_details: '',
    feature_k: '20', feature_k_bin: '1-50', feature_universe_set: '', feature_universe_k: '',
    feature_universe_ranking: '', feature_de_definition: '', space: 'gene_expression',
    target_gene_policy: 'ordinary', target_policy_details: 'No target-specific operation.',
    target_policy_evidence_ids: '', target_policy_confidence: 'explicit',
    target_policy_unresolved_reason: '',
    weighting: 'unweighted', weight_source: '', weight_reference: '', weight_data: '',
    weight_transform: '', metric_family: 'centroid', metric_reported: 'Pearson',
    metric_canonical: 'pearson', wide_display_family: 'pearson',
    matrix_column: 'pseudobulk__gene_expression__control-centered__deg-effect-1-50__target-ordinary__unweighted__pearson',
    confidence: 'explicit', evidence_ids: '', evaluation_sampling: '',
    comparison_axis: 'across_features_per_condition',
    cross_perturbation_group: '', cross_perturbation_method: '',
    discrimination_top_k: '',
    de_definition: '',
    code_review_outcome: 'no_verifiable_code', code_review_evidence_ids: '',
    code_review_details: '', details: '', ...overrides,
  }
}

function context(overrides: Partial<ProtocolContext> = {}): ProtocolContext {
  return {
    protocol_context_id: 'context-1', protocol_id: 'protocol-1', work_id: 'work-1',
    paper: 'paper-1', role: 'model_paper', context_id: 'source-context', dataset: 'dataset-1',
    dataset_reported: '', dataset_identity_relation: '', dataset_identity_details: '',
    subset_scope: 'unknown', subset_details: '',
    intervention_compositions: '[{"genetic":1}]', intervention_mechanisms: '',
    intervention_mechanism_compositions: '', target_context_data: 'perturbation_responses_available',
    target_context_combination_component_support: '', dose_generalization: '', time_generalization: '',
    composition_reporting: '', split_provenance: '', external_training_provenance: '',
    evaluation_sampling: '', reporting_tier: 'main', reporting_tier_evidence_ids: '',
    reporting_tier_details: '', evidence_ids: '', details: '', ...overrides,
  }
}

describe('wide protocol model', () => {
  it('uses the reviewed build-time display identity without frontend reinterpretation', () => {
    const value = protocol()
    expect(visibleIdentity(value)).toBe(value.matrix_column)
  })

  it('never assigns a top-K bin to all-gene protocols and collapses foundation_model into nonlinear_latent', () => {
    expect(wideProtocol(protocol({ feature_set: 'all', feature_k_bin: '>1000' })).size).toBe('N/A')
    expect(wideProtocol(protocol({ space: 'foundation_model' })).space).toBe('nonlinear_latent')
    expect(wideProtocol(protocol({ weighting: 'unweighted' })).weighting).toBe('unweighted')
    expect(wideProtocol(protocol({ weighting: 'weighted', weight_source: 'de_statistic' })).weighting).toBe('weighted')
  })

  it('never assigns a DE object to non-DE protocols', () => {
    expect(wideProtocol(protocol({
      metric_family: 'centroid',
      population: 'pseudobulk',
      de_definition: JSON.stringify({ evaluated_object: 'continuous_evidence' }),
    })).deObject).toBe('N/A')
    expect(wideProtocol(protocol({
      metric_family: 'differential_expression',
      population: 'differential_expression',
      de_definition: JSON.stringify({ evaluated_object: 'continuous_evidence' }),
    })).deObject).toBe('DE score')
  })

  it('renders a readable display-bin title without exposing the internal matrix key', () => {
    expect(wideProtocolTitle(protocol())).toBe(
      'Pearson · Pseudobulk (PBULK) · Control-centered · Differentially expressed genes (DEGs) (1–50) · Gene expression (GEX)',
    )
    expect(wideProtocolTitle(protocol({
      wide_display_family: 'mse', feature_set: 'hvg',
      feature_k_bin: '>1000', space: 'pca',
    }))).toBe(
      'MSE · Pseudobulk (PBULK) · Control-centered · Highly variable genes (HVGs) (>1,000) · Principal-component space (PCA)',
    )
  })

  it('uses compact matrix labels and expanded explanatory labels for v4 lowercase tokens including gene_var, gene_other_stat, and unweighted/weighted', () => {
    expect(POPULATION_REPRESENTATION_ORDER).toEqual([
      'pseudobulk', 'differential_expression', 'single_cell', 'cell_composition', 'gene_var', 'gene_other_stat',
    ])
    expect(bandValueLabel('population', 'pseudobulk')).toBe('PBULK')
    expect(bandValueExpandedLabel('population', 'pseudobulk')).toBe('Pseudobulk (PBULK)')
    expect(bandValueLabel('population', 'gene_var')).toBe('VAR')
    expect(bandValueExpandedLabel('population', 'gene_var')).toBe('Gene variance / SD (VAR)')
    expect(bandValueLabel('population', 'gene_other_stat')).toBe('STAT')
    expect(bandValueExpandedLabel('population', 'gene_other_stat')).toBe('Other gene statistic (STAT)')
    expect(bandValueLabel('space', 'other')).toBe('Other')
    expect(bandValueExpandedLabel('space', 'other')).toBe('Other feature space')
    expect(bandValueLabel('space', 'nonlinear_latent')).toBe('NLE')
    expect(bandValueExpandedLabel('space', 'nonlinear_latent')).toBe('Nonlinear embedding (NLE)')
    expect(bandValueLabel('space', 'not_applicable')).toBe('N/A')
    expect(bandValueExpandedLabel('space', 'not_applicable')).toBe('Not applicable')
    expect(bandValueLabel('weighting', 'unweighted')).toBe('Unweighted')
    expect(bandValueExpandedLabel('weighting', 'unweighted')).toBe('Unweighted (no feature weights)')
    expect(bandValueLabel('weighting', 'weighted')).toBe('Weighted')
    expect(bandValueExpandedLabel('weighting', 'weighted')).toBe('Feature-weighted')
    expect(protocolValueLabel('weightSource', 'de_statistic')).toBe('Differential-expression statistic')
    expect(protocolValueLabel('geneOtherStat', 'skewness')).toBe('Sample skewness')
    expect(protocolValueLabel('geneOtherStat', 'excess_kurtosis')).toBe('Sample excess kurtosis')
    expect(protocolValueLabel('geneOtherStat', 'zero_count')).toBe('Zero-expression cell count')
    expect(bandValueLabel('targetPolicy', 'ordinary')).toBe('Ordinary')
    expect(bandValueExpandedLabel('targetPolicy', 'ordinary')).toBe('Target treated as an ordinary feature')
    expect(protocolValueLabel('referencePopulation', 'none')).toBe('No reference')
    expect(protocolValueLabel('featureRanking', '')).toBe('Not applicable')
    expect(protocolValueLabel('featureSet', 'all')).toBe('All features')
    expect(protocolValueLabel('targetExclusionStage', 'before_feature_selection')).toBe('Excluded before feature selection')
    expect(protocolValueLabel('targetExclusionStage', 'after_feature_selection')).toBe('Excluded after feature selection')
    expect(protocolValueLabel('targetExclusionStage', 'unknown')).toBe('Exclusion stage unknown')
    expect(protocolValueLabel('targetPolicyBackfill', 'yes')).toBe('Backfilled to preserve K')
    expect(protocolValueLabel('targetPolicyBackfill', 'no')).toBe('No backfill (panel shrinks)')
    expect(protocolValueLabel('targetPolicyBackfill', 'unknown')).toBe('Backfill unknown')
    expect(protocolValueLabel('discrepancyKind', 'formula_bug', 'compact')).toBe('Formula bug')
    expect(protocolValueLabel('discrepancyKind', 'aggregation_axis_mismatch', 'compact')).toBe('Aggregation-axis mismatch')
    expect(protocolValueLabel('discrepancyKind', 'target_policy_mismatch', 'compact')).toBe('Target-gene policy mismatch')
    expect(protocolValueLabel('discrepancyRankingImpact', 'changes_rankings', 'expanded')).toBe('May change model rankings')
    expect(protocolValueLabel('discrepancyRankingImpact', 'rank_preserving', 'expanded')).toBe('Rank-preserving')
    expect(protocolValueLabel('discrepancyRankingImpact', 'unknown', 'expanded')).toBe('Ranking impact unknown')
    expect(protocolValueLabel('deTargetClass', 'up', 'expanded')).toBe('Up-regulated')
    expect(protocolValueLabel('deTargetClass', 'down', 'expanded')).toBe('Down-regulated')
    expect(protocolValueLabel('deTargetClass', 'unchanged', 'expanded')).toBe('Unchanged')
  })

  it('registers every controlled value in the public protocol snapshot', () => {
    const liveProtocols = JSON.parse(
      readFileSync(resolve('public/data/protocols.json'), 'utf8'),
    ) as Protocol[]
    const isV4Snapshot = liveProtocols.every((item) => item.population === item.population.toLowerCase())
    const controlledFields = (isV4Snapshot ? [
      ['population', 'population'],
      ['space', 'space'],
      ['centering', 'centering'],
      ['referencePopulation', 'reference_population'],
      ['featureSet', 'feature_set'],
      ['size', 'feature_k_bin'],
      ['featureRanking', 'feature_ranking_basis'],
      ['targetPolicy', 'target_gene_policy'],
      ['targetExclusionStage', 'target_policy_exclusion_stage'],
      ['targetPolicyBackfill', 'target_policy_backfill'],
      ['weighting', 'weighting'],
      ['metricFamily', 'metric_family'],
      ['comparisonAxis', 'comparison_axis'],
      ['crossPerturbation', 'cross_perturbation_group'],
      ['codeReview', 'code_review_outcome'],
      ['discrepancyRankingImpact', 'code_review_discrepancy_ranking_impact'],
      ['weightSource', 'weight_source'],
    ] : [
      ['centering', 'centering'],
      ['referencePopulation', 'reference_population'],
      ['size', 'feature_k_bin'],
      ['featureRanking', 'feature_ranking_basis'],
      ['targetPolicy', 'target_gene_policy'],
      ['targetExclusionStage', 'target_policy_exclusion_stage'],
      ['targetPolicyBackfill', 'target_policy_backfill'],
      ['metricFamily', 'metric_family'],
      ['comparisonAxis', 'comparison_axis'],
      ['crossPerturbation', 'cross_perturbation_group'],
      ['codeReview', 'code_review_outcome'],
      ['discrepancyRankingImpact', 'code_review_discrepancy_ranking_impact'],
    ]) as ReadonlyArray<readonly [Parameters<typeof hasProtocolDisplayLabel>[0], keyof Protocol]>

    for (const [displayField, protocolField] of controlledFields) {
      for (const item of liveProtocols) {
        const raw = String(item[protocolField] ?? '')
        if (!raw && !['featureRanking', 'crossPerturbation'].includes(displayField)) continue
        expect(
          hasProtocolDisplayLabel(displayField, raw),
          `${displayField}: ${raw || '(empty)'}`,
        ).toBe(true)
      }
    }
    for (const item of liveProtocols) {
      const kinds = (item.code_review_discrepancy_kinds ?? '').split(';').map((k) => k.trim()).filter(Boolean)
      for (const kind of kinds) {
        expect(hasProtocolDisplayLabel('discrepancyKind', kind), `discrepancyKind: ${kind}`).toBe(true)
      }
    }
  })

  it('renders matrix-band values and all v4 metric families as human-facing labels with inspectable definitions', () => {
    expect(bandValueLabel('metric', 'mse')).toBe('MSE')
    expect(bandValueLabel('metric', 'mae')).toBe('MAE')
    expect(bandValueLabel('metric', 'joint-nll')).toBe('Joint negative log-likelihood')
    expect(bandValueLabel('metric', 'importance-weighted-elbo')).toBe('Importance-weighted ELBO')
    expect(bandValueLabel('metric', 'running-sum-enrichment')).toBe('Running-sum enrichment (KS)')
    expect(bandValueLabel('metric', 'set-overlap')).toBe('Set overlap')
    expect(bandValueLabel('metric', 'set-intersection-count')).toBe('Set intersection count')
    expect(bandValueLabel('metric', 'direction-reach')).toBe('Direction reach at fixed purity')
    expect(bandValueLabel('metric', 'fraction-within-relative-error')).toBe('Fraction within relative error')
    expect(bandValueLabel('metric', 'mean-squared-relative-error')).toBe('Mean squared relative error')
    expect(bandValueLabel('metric', 'mean-relative-absolute-error')).toBe('Clipped mean relative error')
    expect(bandValueLabel('metric', 'relative-orthogonal-residual')).toBe('Relative orthogonal residual')
    expect(bandValueLabel('metric', 'correlation-matrix-frobenius')).toBe('Correlation-matrix Frobenius distance')
    expect(bandValueLabel('metric', 'standardized-set-specificity')).toBe('Standardized set specificity')
    expect(bandValueLabel('metric', 'projection-slope')).toBe('Uncentered projection slope')
    expect(bandValueLabel('metric', 'regression-slope')).toBe('Linear regression slope')
    expect(bandValueLabel('metric', 'deattenuated-norm-ratio')).toBe('De-attenuated norm ratio')
    expect(bandValueLabel('metric', 'retrieval-rank-mse')).toBe('Identity-retrieval rank (MSE)')
    expect(bandValueLabel('metric', 'retrieval-top1-mae')).toBe('Top-1 identity retrieval (MAE)')
    expect(bandValueLabel('metric', 'transposed-retrieval-rank-mse')).toBe('Prediction-query retrieval rank (MSE)')
    expect(bandValueLabel('metric', 'transposed-retrieval-rank-mae')).toBe('Prediction-query retrieval rank (MAE)')
    expect(bandValueLabel('metric', 'transposed-retrieval-median-rank-mse')).toBe('Prediction-query median rank (MSE)')
    expect(bandValueLabel('metric', 'transposed-retrieval-top5-mse')).toBe('Prediction-query Top-5 accuracy (MSE)')
    expect(bandValueLabel('metric', 'unspecified-retrieval-rank-cosine')).toBe('Retrieval rank (cosine, query unspecified)')
    expect(bandValueLabel('metric', 'source-cell-retrieval-rank-mse')).toBe('Source-cell retrieval rank (MSE)')
    expect(bandValueLabel('metric', 'sampling-corrected-panel-mse-ratio')).toBe('Sampling-corrected panel MSE ratio')
    expect(bandValueLabel('metric', 'top-prefix-overlap-auc')).toBe('Top-prefix overlap AUC')
    expect(bandValueLabel('metric', 'mmd-rbf')).toBe('MMD (Gaussian/RBF)')
    expect(bandValueLabel('metric', 'direction-concordance')).toBe('Direction concordance')
    expect(bandValueLabel('metric', 'r2')).toBe('R²')
    expect(bandValueLabel('metric', 'clipped-r2')).toBe('R² (clipped at 0)')
    expect(bandValueLabel('metric', 'explained-variance')).toBe('Explained variance')
    expect(bandValueLabel('metric', 'marginal-nll')).toBe('Per-gene marginal NLL')
    expect(displayToken('precision')).toBe('Precision')
    expect(displayToken('recall')).toBe('Recall')
    expect(displayToken('f1')).toBe('F1')
    expect(bandValueLabel('metric', 'topk-overlap')).toBe('Top-K set overlap')
    expect(bandValueLabel('metric', 'topk-precision')).toBe('Precision@K')
    expect(bandValueLabel('metric', 'recall-at-k')).toBe('Recall@K')
    expect(bandValueLabel('metric', 'pr-auc-trapezoidal')).toBe('PR-AUC (trapezoidal)')
    expect(bandValueLabel('metric', 'auprc')).toBe('AUPRC')
    expect(bandValueLabel('metric', 'unbiased_singlebandwidth_rbf_mmd_squared')).toBe('Unbiased single-bandwidth RBF MMD²')
    expect(bandValueLabel('metric', 'biased_multibandwidth_rbf_mmd_squared')).toBe('Biased multi-bandwidth RBF MMD²')
    expect(bandValueDescription('metric', 'auprc')).toContain('average precision')
    expect(bandValueDescription('metric', 'sinkhorn-divergence')).toContain('Debiased')
    expect(bandValueDescription('metric', 'sinkhorn-distance')).toContain('self-distance is positive')
    expect(bandValueDescription('metric', 'r2')).toContain('may be negative')
    expect(bandValueDescription('metric', 'clipped-r2')).toContain('replaced by zero')
    expect(bandValueDescription('metric', 'explained-variance')).toContain('constant prediction offset')
    expect(bandValueDescription('metric', 'mae')).toContain('same model ranking')
    expect(bandValueDescription('metric', 'mse')).toContain('squared Euclidean discrepancy')
    expect(bandValueDescription('metric', 'topk-overlap')).toContain('exactly K items')
    expect(bandValueDescription('metric', 'recall-at-k')).toContain('denominator can differ from K')
    expect(bandValueDescription('population', 'pseudobulk')).toContain('pseudobulk')
    expect(bandValueDescription('population', 'cell_composition')).toContain('documented exceptions')
    expect(bandValueDescription('population', 'gene_var')).toContain('variance or standard-deviation')
    expect(bandValueDescription('population', 'gene_other_stat')).toContain('skewness')
    expect(bandValueDescription('weighting', 'unweighted')).toContain('without feature weights')
    expect(bandValueDescription('weighting', 'weighted')).toContain('unequal weights')
    expect(bandValueDescription('metricFamily', 'Cell composition')).toContain('unconstrained population abundance')
    expect(bandValueDescription('size', '1-50')).toContain('exact count')
  })

  it('keeps every registered and live metric heading free of raw identifier casing', () => {
    const registryText = readFileSync(resolve('database/metric_registry.yaml'), 'utf8')
    const registryFamilies = Array.from(
      registryText.matchAll(/^\s*wide_display_family:\s*([a-z0-9-]+)\s*$/gm),
      (match) => match[1],
    )
    expect(registryFamilies.length).toBeGreaterThan(50)
    for (const family of registryFamilies) {
      expect(bandValueLabel('metric', family), `registry family ${family}`).not.toMatch(
        /\b(?:auc|fdr|gsea|l1|l2|mae|mse|nll|rbo|rmse|topk|wasserstein)\b/,
      )
    }

    const liveProtocols = JSON.parse(
      readFileSync(resolve('public/data/protocols.json'), 'utf8'),
    ) as Protocol[]
    const isV4Snapshot = liveProtocols.every((item) => item.population === item.population.toLowerCase())
    const liveFamilies = new Set(liveProtocols.map((item) => item.wide_display_family))
    for (const family of liveFamilies) {
      expect(bandValueLabel('metric', family), `live family ${family}`).not.toMatch(
        /\b(?:auc|fdr|gsea|l1|l2|mae|mse|nll|rbo|rmse|topk|wasserstein)\b/,
      )
    }
    if (isV4Snapshot) {
      expect(liveFamilies.has('mse')).toBe(true)
      expect(liveFamilies.has('mae')).toBe(true)
      expect(liveFamilies.has('MSE')).toBe(false)
      expect(liveFamilies.has('MAE')).toBe(false)
      expect(liveFamilies.has('transposed-retrieval-top5-mse')).toBe(true)
      expect(liveProtocols.every((item) => !('ranking_equivalence_family' in item))).toBe(true)
    }
  })

  it('uses compact role-specific matrix row labels', () => {
    const base: Paper = {
      work_id: '', paper: 'benchmark', citekey: '', display_name: '', title: 'A benchmark',
      authors: ['Ada Lovelace'], authors_display: 'Ada Lovelace', date: '',
      date_precision: '', sort_date: '', year: 2025, publication_role: 'benchmark_paper',
      item_type: '', venue: '', doi: '', url: '', notes: [], citation_count: null,
      citation_source: '', citation_retrieved_at: '',
      repository_url: '', software_version: '', source_commit: '', software_license: '',
      curation_status: '', reviewed_at: '', review_trigger: '', availability_note: '',
    }
    expect(matrixPaperLabel(base)).toBe('Lovelace (2025)')
    expect(matrixPaperLabel({
      ...base, paper: 'cradleVAE', title: 'CRADLE-VAE: a model', publication_role: 'model_paper',
    })).toBe('CRADLE-VAE (2025)')
    expect(matrixPaperLabel({
      ...base, paper: 'cellot', title: 'Learning perturbations', publication_role: 'model_paper',
    })).toBe('CellOT (2025)')
    expect(matrixPaperLabel({
      ...base, paper: 'pallaTabularFoundationModels2026',
      title: 'Tabular Foundation Models Are Competitive', publication_role: 'model_paper',
    })).toBe('TabPFN/TabICL (2025)')
    expect(matrixPaperLabel({
      ...base, paper: 'broad_obesity_ml_competition_2025',
      display_name: 'Broad Obesity Challenge',
      title: 'Obesity Machine Learning Competition: Tackling Metabolic Diseases',
      publication_role: 'competition',
    })).toBe('Broad Obesity Challenge (2025)')
    expect(matrixPaperLabel({
      ...base, paper: 'zhangCommunityMachineLearning2026',
      display_name: 'Broad T-cell Challenge',
      title: 'A community machine learning challenge to predict T-cell differentiation',
      publication_role: 'competition',
    })).toBe('Broad T-cell Challenge (2025)')
  })

  it('keeps main and supplementary tier semantics distinct', () => {
    expect(tierMatches('main', 'main')).toBe(true)
    expect(tierMatches('supplementary', 'main')).toBe(false)
    expect(tierMatches('supplementary', 'main_and_supplementary')).toBe(true)
    expect(tierMatches('', 'main_and_supplementary')).toBe(true)
  })

  it('defaults to the inclusive tier while most contexts remain unclassified', () => {
    expect(DEFAULT_REPORTING_TIER).toBe('main_and_supplementary')
    expect(tierMatches('', DEFAULT_REPORTING_TIER)).toBe(true)
  })

  it('merges atomic records into one paper-by-visible-protocol cell', () => {
    const first = protocol()
    const second = protocol({ protocol_id: 'protocol-2', feature_ranking_basis: 'significance' })
    const cells = buildCells(
      [context(), context({ protocol_context_id: 'context-2', protocol_id: 'protocol-2' })],
      new Map([[first.protocol_id, first], [second.protocol_id, second]]),
    )
    expect(cells.size).toBe(1)
    expect([...cells.values()][0].protocolIds).toEqual(['protocol-1', 'protocol-2'])
  })

  it('keeps unsigned DEG-set and signed direction DE protocols in separate matrix columns when sharing f1', () => {
    const unsignedF1 = protocol({
      protocol_id: 'protocol-deg-set-f1',
      population: 'differential_expression',
      metric_family: 'differential_expression',
      metric_canonical: 'f1',
      wide_display_family: 'f1',
      de_definition: JSON.stringify({ evaluated_object: 'binary_calls' }),
      matrix_column: 'differential_expression__deg-set__gene_expression__control-centered__all__target-ordinary__unweighted__f1',
    })
    const signedUpF1 = protocol({
      protocol_id: 'protocol-deg-dir-up-f1',
      population: 'differential_expression',
      metric_family: 'differential_expression',
      metric_canonical: 'f1',
      wide_display_family: 'f1',
      de_definition: JSON.stringify({ evaluated_object: 'signed_classes', target_class: 'up' }),
      matrix_column: 'differential_expression__deg-direction__gene_expression__control-centered__all__target-ordinary__unweighted__f1',
    })
    const signedDownF1 = protocol({
      protocol_id: 'protocol-deg-dir-down-f1',
      population: 'differential_expression',
      metric_family: 'differential_expression',
      metric_canonical: 'f1',
      wide_display_family: 'f1',
      de_definition: JSON.stringify({ evaluated_object: 'signed_classes', target_class: 'down' }),
      matrix_column: 'differential_expression__deg-direction__gene_expression__control-centered__all__target-ordinary__unweighted__f1',
    })

    expect(wideProtocol(unsignedF1).deObject).toBe('DEG set')
    expect(wideProtocol(signedUpF1).deObject).toBe('DEG direction')
    expect(visibleIdentity(unsignedF1)).not.toBe(visibleIdentity(signedUpF1))
    expect(visibleIdentity(signedUpF1)).toBe(visibleIdentity(signedDownF1))

    const cells = buildCells(
      [
        context({ protocol_context_id: 'ctx-set', protocol_id: 'protocol-deg-set-f1' }),
        context({ protocol_context_id: 'ctx-up', protocol_id: 'protocol-deg-dir-up-f1' }),
        context({ protocol_context_id: 'ctx-down', protocol_id: 'protocol-deg-dir-down-f1' }),
      ],
      new Map([unsignedF1, signedUpF1, signedDownF1].map((item) => [item.protocol_id, item])),
    )
    expect(cells.size).toBe(2)
  })

  it('groups unspecified target-gene policy with ordinary in the visible matrix while preserving other policies', () => {
    const ordinary = protocol({
      protocol_id: 'protocol-ordinary',
      target_gene_policy: 'ordinary',
      matrix_column: 'pseudobulk__gene_expression__control-centered__deg-1-50__target-ordinary__unweighted__pearson',
    })
    const unspecified = protocol({
      protocol_id: 'protocol-unspecified',
      target_gene_policy: 'unspecified',
      matrix_column: 'pseudobulk__gene_expression__control-centered__deg-1-50__target-unspecified__unweighted__pearson',
    })
    const excluded = protocol({
      protocol_id: 'protocol-excluded',
      target_gene_policy: 'exclude_own_target',
      matrix_column: 'pseudobulk__gene_expression__control-centered__deg-1-50__target-exclude_own_target__unweighted__pearson',
    })

    expect(wideProtocol(unspecified).targetPolicy).toBe('ordinary')
    expect(visibleIdentity(unspecified)).toBe(visibleIdentity(ordinary))
    expect(wideProtocol(excluded).targetPolicy).toBe('exclude_own_target')
    expect(visibleIdentity(excluded)).not.toBe(visibleIdentity(ordinary))

    const cells = buildCells(
      [
        context({ protocol_context_id: 'ctx-1', protocol_id: 'protocol-ordinary' }),
        context({ protocol_context_id: 'ctx-2', protocol_id: 'protocol-unspecified' }),
      ],
      new Map([ordinary, unspecified].map((item) => [item.protocol_id, item])),
    )
    expect(cells.size).toBe(1)
    expect([...cells.values()][0].protocolIds).toEqual(['protocol-ordinary', 'protocol-unspecified'])
  })

  it('orders matrix columns by representation (including gene_var and gene_other_stat) before metric identity', () => {
    const base: WideProtocol = {
      id: '', population: 'pseudobulk', space: 'gene_expression', referencePopulation: 'Control',
      featureSet: 'all', size: 'N/A', targetPolicy: 'ordinary', weighting: 'unweighted', metricFamily: 'Expression centroid',
      metric: 'pearson', deObject: 'N/A', crossPerturbation: 'Per condition', prevalence: 1,
    }
    const protocols = [
      { ...base, id: 'stat-last', population: 'gene_other_stat', metric: 'cosine' },
      { ...base, id: 'var-before-stat', population: 'gene_var', metric: 'cosine' },
      { ...base, id: 'metric-would-sort-first', population: 'single_cell', metric: 'cosine' },
      { ...base, id: 'representation-sorts-first', population: 'pseudobulk', metric: 'pearson' },
      { ...base, id: 'space-breaks-tie', population: 'pseudobulk', space: 'pca', metric: 'cosine' },
      { ...base, id: 'de-follows-pbulk', population: 'differential_expression', metric: 'cosine' },
      { ...base, id: 'composition-follows-sc', population: 'cell_composition', metric: 'cosine' },
    ]

    expect(sortWideProtocols(protocols).map((item) => item.id)).toEqual([
      'representation-sorts-first', 'space-breaks-tie', 'de-follows-pbulk',
      'metric-would-sort-first', 'composition-follows-sc', 'var-before-stat', 'stat-last',
    ])
  })

  it('orders feature space, feature set, feature number, weighting, and target-gene policy semantically', () => {
    const base: WideProtocol = {
      id: '', population: 'pseudobulk', space: 'gene_expression', referencePopulation: 'Control',
      featureSet: 'deg', size: '1-50', targetPolicy: 'ordinary', weighting: 'unweighted',
      metricFamily: 'Expression centroid', metric: 'pearson', deObject: 'N/A',
      crossPerturbation: 'Per condition', prevalence: 1,
    }

    expect(sortWideProtocols([
      { ...base, id: 'na', space: 'not_applicable' },
      { ...base, id: 'bio', space: 'biological_program' },
      { ...base, id: 'gex', space: 'gene_expression' },
      { ...base, id: 'pca', space: 'pca' },
      { ...base, id: 'nle', space: 'nonlinear_latent' },
    ]).map((item) => item.id)).toEqual(['gex', 'pca', 'nle', 'bio', 'na'])

    expect(sortWideProtocols([
      { ...base, id: 'weighted', weighting: 'weighted' },
      { ...base, id: 'unweighted', weighting: 'unweighted' },
    ]).map((item) => item.id)).toEqual(['unweighted', 'weighted'])

    expect(sortWideProtocols([
      { ...base, id: 'gt1000', size: '>1000' },
      { ...base, id: '51-250', size: '51-250' },
      { ...base, id: 'na', size: 'N/A' },
      { ...base, id: '251-1000', size: '251-1000' },
      { ...base, id: '1-50', size: '1-50' },
    ]).map((item) => item.id)).toEqual(['na', '1-50', '51-250', '251-1000', 'gt1000'])

    expect(sortWideProtocols([
      { ...base, id: 'excl', targetPolicy: 'exclude_own_target' },
      { ...base, id: 'force', targetPolicy: 'force_include_target' },
      { ...base, id: 'ord', targetPolicy: 'ordinary' },
    ]).map((item) => item.id)).toEqual(['ord', 'excl', 'force'])

    expect(sortWideProtocols([
      { ...base, id: 'ctrl', referencePopulation: 'Control' },
      { ...base, id: 'none', referencePopulation: 'None' },
      { ...base, id: 'train', referencePopulation: 'Training Perturbations' },
    ]).map((item) => item.id)).toEqual(['none', 'ctrl', 'train'])
  })

  it('groups columns by Representation then Metric (most prevalent first) in metric-grouped mode', () => {
    const base: WideProtocol = {
      id: '', population: 'pseudobulk', space: 'gene_expression', referencePopulation: 'Control',
      featureSet: 'deg', size: '1-50', targetPolicy: 'ordinary', weighting: 'unweighted',
      metricFamily: 'Expression centroid', metric: 'pearson', deObject: 'N/A',
      crossPerturbation: 'Per condition', prevalence: 1,
    }
    const sorted = sortWideProtocols([
      { ...base, id: 'rare-cosine', metric: 'cosine', featureSet: 'all', prevalence: 1 },
      { ...base, id: 'pearson-deg', metric: 'pearson', featureSet: 'deg', prevalence: 5 },
      { ...base, id: 'pearson-all', metric: 'pearson', featureSet: 'all', prevalence: 4 },
      { ...base, id: 'sc-pearson', population: 'single_cell', metric: 'pearson', prevalence: 10 },
    ], 'metric-grouped')

    expect(sorted.map((item) => item.id)).toEqual([
      'pearson-all', 'pearson-deg', 'rare-cosine', 'sc-pearson',
    ])
  })

  it('uses one canonical representation-first hierarchy for matrix bands', () => {
    expect(MATRIX_BAND_ORDER).toEqual([
      'population', 'space', 'referencePopulation', 'featureSet', 'size', 'targetPolicy', 'weighting',
      'deObject', 'metric',
    ])
  })

  it('routes cross-condition comparison axes out of Per-condition even without cross_perturbation_group', () => {
    expect(wideProtocol(protocol({ comparison_axis: 'across_features_per_condition' })).crossPerturbation).toBe('Per condition')
    expect(wideProtocol(protocol({ comparison_axis: 'across_cells_and_features_per_condition' })).crossPerturbation).toBe('Per condition')
    expect(wideProtocol(protocol({ comparison_axis: 'across_features_per_cell' })).crossPerturbation).toBe('Per condition')
    expect(wideProtocol(protocol({ comparison_axis: 'unresolved' })).crossPerturbation).toBe('Per condition')
    expect(wideProtocol(protocol({ comparison_axis: 'across_conditions_and_features' })).crossPerturbation).toBe('Across Conditions And Features')
    expect(wideProtocol(protocol({ comparison_axis: 'across_conditions_per_feature' })).crossPerturbation).toBe('Across Conditions Per Feature')
    expect(wideProtocol(protocol({ comparison_axis: 'other' })).crossPerturbation).toBe('Other')
    expect(wideProtocol(protocol({
      comparison_axis: 'across_conditions_per_feature',
      cross_perturbation_group: 'hit_retrieval',
    })).crossPerturbation).toBe('Hit Retrieval')
  })

  it('offers only interventions backed by visible matrix protocols', () => {
    const visible = protocol()
    const hidden = protocol({ protocol_id: 'protocol-2', matrix_column: '' })
    const contexts = [
      context(),
      context({
        protocol_context_id: 'context-2', protocol_id: 'protocol-2',
        intervention_compositions: '[{"biological":1}]',
      }),
    ]

    expect(availableInterventionKeys(
      contexts, new Map([[visible.protocol_id, visible], [hidden.protocol_id, hidden]]),
    )).toEqual(['genetic:1'])
  })
})

describe('paper and task semantics', () => {
  it('uses the agreed intervention and target-context labels', () => {
    expect(interventionLabel('genetic:1')).toBe('Single-gene perturbation')
    expect(targetContextDataLabel('controls_only')).toBe('Controls only (zero-shot)')
  })

  it('sorts role blocks before exact chronology', () => {
    const base = {
      work_id: '', citekey: '', display_name: '', authors: ['A Example'], authors_display: 'A Example',
      date: '', date_precision: 'day', year: 2025, item_type: '', venue: '', doi: '',
      url: '', notes: [], citation_count: null, citation_source: '', citation_retrieved_at: '',
      repository_url: '', software_version: '', source_commit: '', software_license: '',
      curation_status: '', reviewed_at: '', review_trigger: '', availability_note: '',
    }
    const papers = [
      { ...base, paper: 'model', title: 'Model', publication_role: 'model_paper', sort_date: '2024-01-01' },
      { ...base, paper: 'benchmark-late', title: 'Late', publication_role: 'benchmark_paper', sort_date: '2025-02-01' },
      { ...base, paper: 'benchmark-early', title: 'Early', publication_role: 'benchmark_paper', sort_date: '2025-01-01' },
    ] as Paper[]
    expect(sortPapers(papers).map((paper) => paper.paper)).toEqual([
      'benchmark-early', 'benchmark-late', 'model',
    ])
  })
})

describe('exported public snapshot', () => {
  const dataRoot = resolve(process.cwd(), 'public/data')
  const papers = JSON.parse(readFileSync(resolve(dataRoot, 'papers.json'), 'utf8')) as Paper[]
  const protocols = JSON.parse(readFileSync(resolve(dataRoot, 'protocols.json'), 'utf8')) as Protocol[]
  const contexts = JSON.parse(readFileSync(resolve(dataRoot, 'contexts.json'), 'utf8')) as ProtocolContext[]
  const datasets = JSON.parse(readFileSync(resolve(dataRoot, 'datasets.json'), 'utf8')) as Dataset[]

  it('contains the six challenge records in the audited database', () => {
    const competitions = papers.filter((paper) => paper.publication_role === 'competition')
    expect(competitions).toHaveLength(6)
    expect(competitions.every((paper) => paper.year)).toBe(true)
    const vcc2025 = competitions.find((paper) => paper.citekey === 'arcVirtualCellChallengeWrapUp2025')
    expect(vcc2025).toBeDefined()
    expect(matrixPaperLabel(vcc2025!)).toBe('Virtual Cell Challenge (2025)')
  })

  it('keeps CellularAI searchable without inventing protocol rows', () => {
    expect(papers.find((paper) => paper.citekey === 'cellularAI')).toMatchObject({
      publication_role: 'model_release', item_type: 'webpage', year: 2026,
    })
    expect(protocols.some((protocol) => protocol.paper === 'cellularAI')).toBe(false)
    expect(contexts.some((context) => context.paper === 'cellularAI')).toBe(false)
  })

  it('uses Ni et al.\'s online-publication date for chronology', () => {
    const paper = papers.find((item) => item.citekey === 'niBenchmarkingBiologicalKnowledgegraph2027')
    expect(paper).toMatchObject({ date: '2026-10-09', year: 2026, sort_date: '2026-10-09' })
  })

  it('has resolvable protocol references and a non-empty default stratum', () => {
    const ids = new Set(protocols.map((item) => item.protocol_id))
    expect(contexts.every((item) => ids.has(item.protocol_id))).toBe(true)
    expect(contexts.some((item) =>
      item.dataset === 'replogle2022_k562_essential' &&
      item.intervention_compositions === '[{"genetic":1}]' &&
      item.target_context_data === 'perturbation_responses_available' &&
      item.reporting_tier === 'main',
    )).toBe(true)
  })

  it('offers only datasets backed by at least ten distinct papers with matrix protocols', () => {
    const protocolsById = new Map(protocols.map((item) => [item.protocol_id, item]))
    const options = eligibleDatasets(datasets, contexts, protocolsById)

    expect(MIN_DATASET_PAPERS).toBe(10)
    expect(options).toHaveLength(23)
    expect(options.some((item) => item.id === 'ursu2020_tp53_kras_variants')).toBe(false)
    expect(options.some((item) => item.id === 'replogle2022_k562_essential')).toBe(true)
    expect(options.some((item) => item.id === 'lotfollahi2023_sciplex_combo')).toBe(true)
  })

  it('unions matching datasets across selected intervention compositions', () => {
    const protocolsById = new Map(protocols.map((item) => [item.protocol_id, item]))
    const genetic = eligibleDatasetsForInterventions(
      datasets, contexts, protocolsById, new Set(['genetic:1']),
    )
    const combined = eligibleDatasetsForInterventions(
      datasets, contexts, protocolsById, new Set(['genetic:1', 'chemical:1']),
    )

    expect(combined.length).toBeGreaterThan(genetic.length)
    expect(combined.some((item) => item.id === 'replogle2022_k562_essential')).toBe(true)
    expect(combined.some((item) => item.id === 'srivatsan2020_sciplex3')).toBe(true)
  })

  it('contains no local filesystem provenance', () => {
    const serialized = JSON.stringify({ papers, protocols, contexts })
    expect(serialized).not.toMatch(/\/Users\/|file:\/\/|\\\\Users\\\\/)
  })

  it('formats snake_case canonical metrics, statistical methods, item types, and coverage notes cleanly', () => {
    expect(displayToken('adjusted_rand_index')).toBe('Adjusted Rand index')
    expect(displayToken('frechet_distance')).toBe('Fréchet distance')
    expect(displayToken('importance_weighted_elbo')).toBe('Importance-weighted ELBO')
    expect(displayToken('earth_movers_distance')).toBe("Earth mover's distance")
    expect(displayToken('cosine_similarity_matrix_frobenius')).toBe('Cosine similarity matrix Frobenius')
    expect(displayToken('deseq2')).toBe('DESeq2')
    expect(displayToken('mann_whitney_u')).toBe('Mann–Whitney U')
    expect(displayToken('wilcoxon_rank_sum')).toBe('Wilcoxon rank-sum')
    expect(displayToken('wilcoxon_mann_whitney')).toBe('Wilcoxon–Mann–Whitney')
    expect(displayToken('benjamini_hochberg')).toBe('Benjamini–Hochberg')
    expect(displayToken('adjusted_p_value')).toBe('Adjusted p-value')
    expect(displayToken('t_test')).toBe('t-test')
    expect(displayToken('t_test_overestim_var')).toBe('t-test (overestim. var.)')
    expect(displayToken('effect_size_only')).toBe('Effect size only')
    expect(displayToken('not_applicable')).toBe('Not applicable')
    expect(displayToken('z_score_features')).toBe('Z-score features')

    expect(itemTypeLabel('journalArticle')).toBe('Journal article')
    expect(itemTypeLabel('conferencePaper')).toBe('Conference paper')
    expect(formatCoverageNote('complete_reported_eight_metric_Cell_Eval_panel')).toBe(
      'Complete reported eight metric Cell Eval panel',
    )
    expect(formatCoverageNote('complete_reported_pearson_protocols_on_four_gears_datasets')).toBe(
      'Complete reported Pearson protocols on four GEARS datasets',
    )
    expect(formatCoverageNote(
      'complete_direct_response_panel_excluding_ablations_runtime_biological_interpretation_inverse_design_and_unrelated_generation',
    )).toBe(
      'Complete direct response panel excluding ablations, runtime, biological interpretation, inverse design, and unrelated generation',
    )
    expect(interventionLabel('chemical:1+genetic:1')).toBe('1 compound + 1 gene')
    expect(bandValueDescription('size', '51-250')).toContain('51–250 range')
    expect(bandValueDescription('size', 'truth-set-sized')).not.toContain('truth-set-sized range')
    expect(bandValueDescription('size', 'variable')).not.toContain('variable range')
    expect(compareBandValues('metric', 'topk-precision', 'r2')).toBeLessThan(0)
    expect(visiblePublicationRole('model_release')).toBe('model_paper')
  })
})
