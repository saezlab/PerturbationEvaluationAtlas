import ontologyReferenceSource from '../content/ontology_reference.json'
import type {
  Dataset, MatrixCell, Paper, Protocol, ProtocolContext, PublicationRole,
  ReportingTier, WideProtocol,
} from './types'

export const MIN_DATASET_PAPERS = 10
export const DEFAULT_REPORTING_TIER: ReportingTier = 'main_and_supplementary'

export type VisiblePublicationRole = Exclude<PublicationRole, 'model_release'>

export const ROLE_LABELS: Record<PublicationRole, string> = {
  benchmark_paper: 'Benchmark papers',
  model_paper: 'Model papers',
  model_release: 'Model releases',
  competition: 'Community challenges',
}
export const ROLE_SINGULAR_LABELS: Record<PublicationRole, string> = {
  benchmark_paper: 'Benchmark paper',
  model_paper: 'Model paper',
  model_release: 'Model release',
  competition: 'Community challenge',
}
export const ROLE_ORDER: PublicationRole[] = [
  'benchmark_paper', 'model_paper', 'model_release', 'competition',
]
export const VISIBLE_ROLE_ORDER: VisiblePublicationRole[] = [
  'benchmark_paper', 'model_paper', 'competition',
]

export function visiblePublicationRole(role: PublicationRole): VisiblePublicationRole {
  return role === 'model_release' ? 'model_paper' : role
}
export const METRIC_FAMILY_ORDER = [
  'Expression centroid', 'Marginal distribution', 'Joint distribution',
  'Differential expression', 'Cell composition', 'Other',
]
export const TARGET_CONTEXT_ORDER = [
  'no_target_context_data', 'controls_only', 'perturbation_responses_available',
] as const
export const REPRESENTATION_BAND_ORDER = [
  'population', 'space', 'referencePopulation', 'featureSet', 'size', 'targetPolicy', 'weighting',
] as const satisfies ReadonlyArray<keyof WideProtocol>
export const POPULATION_REPRESENTATION_ORDER = [
  'pseudobulk', 'differential_expression', 'single_cell', 'cell_composition', 'gene_var', 'gene_other_stat',
] as const
export const BAND_VALUE_ORDER: Partial<Record<keyof WideProtocol, readonly string[]>> = {
  population: POPULATION_REPRESENTATION_ORDER,
  space: ['gene_expression', 'pca', 'nonlinear_latent', 'biological_program', 'other', 'not_applicable'],
  referencePopulation: ['None', 'Control', 'Training Perturbations', 'Additive Single Perturbations', 'Other'],
  featureSet: ['all', 'hvg', 'heg', 'deg', 'curated', 'other'],
  size: ['N/A', '1-50', '51-250', '251-1000', '>1000', 'truth-set-sized', 'variable'],
  targetPolicy: ['ordinary', 'exclude_own_target', 'exclude_all_panel_targets', 'force_include_target', 'not_applicable'],
  weighting: ['unweighted', 'weighted'],
  deObject: ['N/A', 'DEG set', 'DEG direction', 'DE ranking', 'DE score', 'Pending evidence review'],
  crossPerturbation: [
    'Per condition',
    'Perturbation Discrimination',
    'Relational Structure',
    'Effect Size',
    'Hit Retrieval',
    'Across Conditions Per Feature',
    'Across Conditions And Features',
    'Other',
  ],
}
export const METRIC_BAND_ORDER = [
  'deObject', 'metric',
] as const satisfies ReadonlyArray<keyof WideProtocol>
export const MATRIX_BAND_ORDER = [
  ...REPRESENTATION_BAND_ORDER, ...METRIC_BAND_ORDER,
] as const
export type MatrixBandKey = (typeof MATRIX_BAND_ORDER)[number]
export const METRIC_GROUPED_BAND_ORDER: readonly MatrixBandKey[] = [
  'population', 'metric', 'space', 'referencePopulation', 'featureSet',
  'size', 'targetPolicy', 'weighting', 'deObject',
]
export type ColumnGrouping = 'metric-grouped' | 'representation-first'
export const DEFAULT_COLUMN_GROUPING: ColumnGrouping = 'metric-grouped'

export function bandOrderForGrouping(grouping: ColumnGrouping): readonly MatrixBandKey[] {
  return grouping === 'metric-grouped' ? METRIC_GROUPED_BAND_ORDER : MATRIX_BAND_ORDER
}

export function splitIds(value: string): string[] {
  return value ? value.split(';').map((item) => item.trim()).filter(Boolean) : []
}

export function formatToken(value = ''): string {
  return value.replaceAll('_', ' ').replace(/\b\w/g, (letter) => letter.toUpperCase())
}

const ITEM_TYPE_LABELS: Record<string, string> = {
  journalArticle: 'Journal article',
  conferencePaper: 'Conference paper',
  preprint: 'Preprint',
  webpage: 'Webpage',
}

export function itemTypeLabel(value = ''): string {
  if (!value) return 'Not recorded'
  if (ITEM_TYPE_LABELS[value]) return ITEM_TYPE_LABELS[value]
  const spaced = value
    .replace(/([a-z])([A-Z])/g, '$1 $2')
    .replaceAll('_', ' ')
    .trim()
  return spaced.charAt(0).toUpperCase() + spaced.slice(1).toLowerCase()
}

const COVERAGE_TERM_CASE: Record<string, string> = {
  auprc: 'AUPRC',
  auroc: 'AUROC',
  de: 'DE',
  deg: 'DEG',
  gears: 'GEARS',
  hvg: 'HVG',
  k562: 'K562',
  lfc: 'LFC',
  mae: 'MAE',
  mmd: 'MMD',
  mse: 'MSE',
  nadig: 'Nadig',
  norman: 'Norman',
  pearson: 'Pearson',
  pereggrn: 'PEREGGRN',
  perturbqa: 'PerturbQA',
  replogle: 'Replogle',
  rmse: 'RMSE',
  sciplex: 'SciPlex',
}

export function formatCoverageNote(value = ''): string {
  const spaced = value
    .replaceAll('_', ' ')
    .replace(/\s+/g, ' ')
    .replace(
      /\bexcluding ablations runtime biological interpretation inverse design and unrelated generation\b/gi,
      'excluding ablations, runtime, biological interpretation, inverse design, and unrelated generation',
    )
    .replace(
      /\bexcluding ablations runtime support stratification and biological interpretation\b/gi,
      'excluding ablations, runtime, support stratification, and biological interpretation',
    )
    .replace(
      /\bexcluding representation benchmarks ablations and compute\b/gi,
      'excluding representation benchmarks, ablations, and compute',
    )
    .replace(/\b([a-z0-9]+)\b/g, (word) => COVERAGE_TERM_CASE[word] ?? word)
    .trim()
  if (!spaced) return ''
  return spaced.charAt(0).toUpperCase() + spaced.slice(1)
}

const DISPLAY_TOKENS: Record<string, string> = {
  '1nn': '1-NN', ari: 'ARI', auc: 'AUC', aucell: 'AUCell', auprc: 'AUPRC', auroc: 'AUROC',
  benjamini: 'Benjamini', bio: 'BIO', ccc: 'CCC', cds: 'CDS', comp: 'COMP', de: 'DE',
  deg: 'DEG', degs: 'DEGs', deseq2: 'DESeq2', edger: 'edgeR', elbo: 'ELBO',
  euclidean: 'Euclidean', f1: 'F1', fdr: 'FDR', fm: 'FM', frechet: 'Fréchet',
  frobenius: 'Frobenius', gaussian: 'Gaussian', gex: 'GEX', gsea: 'GSEA', gsva: 'GSVA',
  heg: 'HEG', hegs: 'HEGs', hochberg: 'Hochberg', hvg: 'HVG', hvgs: 'HVGs',
  ilisi: 'iLISI', iwelbo: 'IWELBO', jsd: 'JSD', k: 'K', kl: 'KL', knn: 'kNN',
  ks: 'KS', l1: 'L1', l2: 'L2', limma: 'limma', mae: 'MAE', mann: 'Mann',
  manhattan: 'Manhattan', mcc: 'MCC', mdt: 'MDT', mlm: 'MLM', mmd: 'MMD',
  mrr: 'MRR', mse: 'MSE', msre: 'MSRE', n: 'N', nb: 'NB', nle: 'NLE', nll: 'NLL',
  nmi: 'NMI', ols: 'OLS', ora: 'ORA', ot: 'OT', pbulk: 'PBULK', pca: 'PCA',
  pcs: 'PCs', pds: 'PDS', pearson: 'Pearson', pr: 'PR', r2: 'R²', rand: 'Rand',
  rbf: 'RBF', rbo: 'RBO', rmse: 'RMSE', sc: 'SC', sd: 'SD', sinkhorn: 'Sinkhorn',
  spearman: 'Spearman', stat: 'STAT', svd: 'SVD', top1: 'Top-1', top5: 'Top-5',
  top10: 'Top-10', topk: 'Top-K', tvd: 'TVD', udt: 'UDT', ulm: 'ULM',
  umap: 'UMAP', umi: 'UMI', var: 'VAR', viper: 'VIPER', waggr: 'WAGGR',
  wasserstein: 'Wasserstein', whitney: 'Whitney',
}

const DISPLAY_LABELS: Record<string, string> = {
  'adjusted-p-value': 'Adjusted p-value',
  'adjusted-rand-index': 'Adjusted Rand index',
  'balanced-accuracy': 'Balanced accuracy',
  'benjamini-hochberg': 'Benjamini–Hochberg',
  biased_multibandwidth_rbf_mmd_squared: 'Biased multi-bandwidth RBF MMD²',
  biased_singlebandwidth_rbf_mmd: 'Biased single-bandwidth RBF MMD',
  biased_singlebandwidth_rbf_mmd_squared: 'Biased single-bandwidth RBF MMD²',
  'classifier-two-sample-error': 'Classifier two-sample error',
  clipped_mean_relative_absolute_error: 'Clipped mean relative absolute error',
  'clipped-r2': 'R² (clipped at 0)',
  compute_gene_other_stat: 'Compute other per-gene statistic',
  'concordance-correlation': 'Concordance correlation coefficient',
  'correlation-matrix-frobenius': 'Correlation-matrix Frobenius distance',
  correlation_matrix_frobenius_distance: 'Correlation-matrix Frobenius distance',
  cosine_similarity_matrix_frobenius: 'Cosine similarity matrix Frobenius',
  'cross-perturbation-effect-size-agreement': 'Effect-size agreement across perturbations',
  deattenuated_cosine_similarity: 'De-attenuated cosine similarity',
  deattenuated_mse: 'De-attenuated squared error',
  'deattenuated-norm-ratio': 'De-attenuated norm ratio',
  'direction-concordance': 'Direction concordance',
  'direction-fidelity-yield': 'Direction fidelity yield',
  'direction-reach': 'Direction reach at fixed purity',
  direction_reach_at_fixed_purity: 'Direction reach at fixed purity',
  'earth-movers-distance': "Earth mover's distance",
  'effect-size-only': 'Effect size only',
  'effect-size-recovery': 'Effect-size recovery ratio',
  'energy-distance': 'Energy distance',
  'explained-variance': 'Explained variance',
  'fraction-within-relative-error': 'Fraction within relative error',
  'frechet-distance': 'Fréchet distance',
  'importance-weighted-elbo': 'Importance-weighted ELBO',
  'jensen-shannon-divergence': 'Jensen–Shannon divergence',
  'joint-nll': 'Joint negative log-likelihood',
  joint_negative_log_likelihood: 'Joint negative log-likelihood',
  'kl-divergence': 'KL divergence',
  'knn-manifold-precision': 'Generative manifold precision',
  'knn-manifold-recall': 'Generative manifold recall',
  'macro-auroc': 'Macro-AUROC',
  'macro-f1': 'Macro-F1',
  mae: 'MAE',
  'mann-whitney-u': 'Mann–Whitney U',
  'marginal-nll': 'Per-gene marginal NLL',
  marginal_negative_log_likelihood: 'Per-gene marginal NLL',
  'matthews-correlation-coefficient': 'Matthews correlation (MCC)',
  'mean-relative-absolute-error': 'Clipped mean relative error',
  'mean-squared-relative-error': 'Mean squared relative error',
  mmd: 'MMD',
  mmd_linear: 'Linear-kernel MMD',
  'mmd-rbf': 'MMD (Gaussian/RBF)',
  mmd_rbf_squared: 'Squared Gaussian/RBF MMD²',
  mse: 'MSE',
  'neighborhood-agreement-rbo': 'Neighborhood agreement (RBO)',
  'normalized-frobenius-error': 'Normalized Frobenius error',
  ols_regression_slope: 'Linear regression slope (OLS)',
  'pattern-consistency': 'Pattern consistency',
  perturbation_discrimination_score: 'Perturbation Discrimination Score',
  'p-value': 'p-value',
  'pr-auc-davis-goadrich': 'PR-AUC (Davis–Goadrich)',
  'pr-auc-trapezoidal': 'PR-AUC (trapezoidal)',
  'precision-at-fixed-recall': 'Precision at target recall',
  'projection-slope': 'Uncentered projection slope',
  'r2-clipped-at-zero': 'R² (clipped at 0)',
  'recall-at-fdr': 'Recall at empirical FDR',
  'recall-at-k': 'Recall@K',
  'regression-slope': 'Linear regression slope',
  'relative-mae': 'Relative MAE',
  'relative-orthogonal-residual': 'Relative orthogonal residual',
  'replicate-stable-operator-recovery': 'Replicate-stable operator recovery',
  'retrieval-median-rank-cosine': 'Identity-retrieval median rank (cosine)',
  'retrieval-median-rank-mae': 'Identity-retrieval median rank (MAE)',
  'retrieval-median-rank-mse': 'Identity-retrieval median rank (MSE)',
  'retrieval-rank-cosine': 'Identity-retrieval rank (cosine)',
  'retrieval-rank-energy': 'Identity-retrieval rank (energy distance)',
  'retrieval-rank-mae': 'Identity-retrieval rank (MAE)',
  'retrieval-rank-mse': 'Identity-retrieval rank (MSE)',
  'retrieval-rank-pearson': 'Identity-retrieval rank (Pearson)',
  'retrieval-rank-topk-recall': 'Identity-retrieval rank (Top-K overlap)',
  'retrieval-rank-unspecified': 'Identity-retrieval rank (distance unspecified)',
  'retrieval-reciprocal-rank-cosine': 'Identity-retrieval reciprocal rank (cosine)',
  'retrieval-reciprocal-rank-mse': 'Identity-retrieval reciprocal rank (MSE)',
  'retrieval-top1-cosine': 'Top-1 identity retrieval (cosine)',
  'retrieval-top1-mae': 'Top-1 identity retrieval (MAE)',
  'retrieval-top1-mse': 'Top-1 identity retrieval (MSE)',
  'retrieval-top5-cosine': 'Top-5 identity retrieval (cosine)',
  'retrieval-top5-mse': 'Top-5 identity retrieval (MSE)',
  'retrieval-top10-cosine': 'Top-10 identity retrieval (cosine)',
  retrieval_median_rank: 'Retrieval median rank',
  retrieval_reciprocal_rank: 'Retrieval reciprocal rank (MRR)',
  robust_standardized_specificity: 'Robust standardized set specificity',
  'running-sum-enrichment': 'Running-sum enrichment (KS)',
  'sampling-corrected-panel-mse-ratio': 'Sampling-corrected panel MSE ratio',
  'scaled-ilisi': 'Scaled iLISI',
  'scanpy-score-genes': 'Scanpy score_genes',
  'set-intersection-count': 'Set intersection count',
  'set-overlap': 'Set overlap',
  'set-overlap-at-truth-size': 'Set overlap at truth-set size',
  'similarity-matrix-frobenius': 'Similarity-matrix Frobenius distance',
  'sinkhorn-distance': 'Sinkhorn distance',
  'sinkhorn-divergence': 'Sinkhorn divergence',
  'sliced-wasserstein-1': 'Sliced Wasserstein-1',
  'source-cell-retrieval-rank-mse': 'Source-cell retrieval rank (MSE)',
  source_cell_retrieval_score: 'Source-cell proximity rank score',
  'squared-pearson': 'Squared Pearson correlation',
  'standardized-set-specificity': 'Standardized set specificity',
  sum_wasserstein_1: 'Summed 1-Wasserstein distance',
  'symmetric-gaussian-kl': 'Symmetric Gaussian KL',
  'symmetrized-kl-divergence': 'Symmetrized KL divergence',
  't-test': 't-test',
  't-test-distance': 't-test distance',
  't-test-overestim-var': 't-test (overestim. var.)',
  'top-prefix-overlap-auc': 'Top-prefix overlap AUC',
  'topk-overlap': 'Top-K set overlap',
  'topk-precision': 'Precision@K',
  topk_retrieval_accuracy: 'Top-K retrieval accuracy',
  'transposed-retrieval-median-rank-cosine': 'Prediction-query median rank (cosine)',
  'transposed-retrieval-median-rank-mae': 'Prediction-query median rank (MAE)',
  'transposed-retrieval-median-rank-mse': 'Prediction-query median rank (MSE)',
  'transposed-retrieval-rank-cosine': 'Prediction-query retrieval rank (cosine)',
  'transposed-retrieval-rank-energy': 'Prediction-query retrieval rank (energy distance)',
  'transposed-retrieval-rank-mae': 'Prediction-query retrieval rank (MAE)',
  'transposed-retrieval-rank-mse': 'Prediction-query retrieval rank (MSE)',
  'transposed-retrieval-rank-pearson': 'Prediction-query retrieval rank (Pearson)',
  'transposed-retrieval-rank-topk-recall': 'Prediction-query retrieval rank (Top-K overlap)',
  'transposed-retrieval-rank-unspecified': 'Prediction-query retrieval rank (distance unspecified)',
  'transposed-retrieval-reciprocal-rank-cosine': 'Prediction-query reciprocal rank (cosine)',
  'transposed-retrieval-reciprocal-rank-mse': 'Prediction-query reciprocal rank (MSE)',
  'transposed-retrieval-top1-cosine': 'Prediction-query Top-1 accuracy (cosine)',
  'transposed-retrieval-top1-mae': 'Prediction-query Top-1 accuracy (MAE)',
  'transposed-retrieval-top1-mse': 'Prediction-query Top-1 accuracy (MSE)',
  'transposed-retrieval-top5-cosine': 'Prediction-query Top-5 accuracy (cosine)',
  'transposed-retrieval-top5-mae': 'Prediction-query Top-5 accuracy (MAE)',
  'transposed-retrieval-top5-mse': 'Prediction-query Top-5 accuracy (MSE)',
  'transposed-retrieval-top10-cosine': 'Prediction-query Top-10 accuracy (cosine)',
  'transposed-retrieval-top10-mse': 'Prediction-query Top-10 accuracy (MSE)',
  'truth-topk-predicted-rank': 'Predicted rank of observed Top-K',
  'two-sample-1nn-accuracy': 'Two-sample 1-NN accuracy',
  unbiased_multibandwidth_rbf_mmd_squared: 'Unbiased multi-bandwidth RBF MMD²',
  unbiased_singlebandwidth_rbf_mmd_squared: 'Unbiased single-bandwidth RBF MMD²',
  uncentered_projection_slope: 'Uncentered projection slope',
  'unspecified-retrieval-rank-cosine': 'Retrieval rank (cosine, query unspecified)',
  'unspecified-retrieval-rank-mae': 'Retrieval rank (MAE, query unspecified)',
  'unspecified-retrieval-rank-mse': 'Retrieval rank (MSE, query unspecified)',
  'unspecified-retrieval-rank-pearson': 'Retrieval rank (Pearson, query unspecified)',
  'unspecified-retrieval-rank-unspecified': 'Retrieval rank (distance & query unspecified)',
  unweighted_enrichment_score: 'Running-sum enrichment (KS)',
  wasserstein: 'Wasserstein distance',
  'wasserstein-1': 'Wasserstein-1',
  'wasserstein-2': 'Wasserstein-2',
  'wilcoxon-mann-whitney': 'Wilcoxon–Mann–Whitney',
  'wilcoxon-rank-sum': 'Wilcoxon rank-sum',
  'z-score-features': 'Z-score features',
}

const NORMALIZED_DISPLAY_LABELS = new Map(
  Object.entries(DISPLAY_LABELS).map(([key, labelValue]) => [
    key.toLowerCase().replaceAll('_', '-'),
    labelValue,
  ]),
)

const RETRIEVAL_DISTANCE_LABELS: Record<string, string> = {
  cosine: 'cosine',
  energy: 'energy distance',
  mae: 'MAE',
  mse: 'MSE',
  pearson: 'Pearson',
  'topk-recall': 'Top-K overlap',
  unspecified: 'distance unspecified',
}

function formatDerivedRetrievalFamily(normalized: string): string | null {
  const match = normalized.match(
    /^(retrieval|transposed-retrieval|unspecified-retrieval)-(rank|median-rank|reciprocal-rank|top\d+)-(.+)$/,
  )
  if (!match) return null
  const [, prefix, summary, distRaw] = match
  const dist = RETRIEVAL_DISTANCE_LABELS[distRaw] ?? displayToken(distRaw)
  const topMatch = summary.match(/^top(\d+)$/)
  if (prefix === 'unspecified-retrieval') {
    const suffix = distRaw === 'unspecified' ? 'distance & query unspecified' : `${dist}, query unspecified`
    if (topMatch) return `Top-${topMatch[1]} retrieval accuracy (${suffix})`
    if (summary === 'median-rank') return `Retrieval median rank (${suffix})`
    if (summary === 'reciprocal-rank') return `Retrieval reciprocal rank (${suffix})`
    return `Retrieval rank (${suffix})`
  }
  if (prefix === 'transposed-retrieval') {
    if (topMatch) return `Prediction-query Top-${topMatch[1]} accuracy (${dist})`
    if (summary === 'median-rank') return `Prediction-query median rank (${dist})`
    if (summary === 'reciprocal-rank') return `Prediction-query reciprocal rank (${dist})`
    return `Prediction-query retrieval rank (${dist})`
  }
  if (topMatch) return `Top-${topMatch[1]} identity retrieval (${dist})`
  if (summary === 'median-rank') return `Identity-retrieval median rank (${dist})`
  if (summary === 'reciprocal-rank') return `Identity-retrieval reciprocal rank (${dist})`
  return `Identity-retrieval rank (${dist})`
}

const METRIC_DESCRIPTIONS: Record<string, string> = {
  auprc: 'Area under the precision–recall curve. Groups average precision (step-function area), trapezoidal PR-AUC, Davis–Goadrich PR-AUC, and unpinned AUPRC under one heading; open a filled cell for the exact estimator and evidence.',
  'clipped-r2': 'Standard R² with every negative value replaced by zero. This can create ties among poorly performing predictions. Open a filled cell for the exact aggregation and evidence.',
  'correlation-matrix-frobenius': 'Frobenius norm of the difference between predicted and observed feature–feature correlation matrices within a condition.',
  'deattenuated-norm-ratio': 'Split-replicate noise-corrected ratio comparing observed and predicted perturbation response norms (1.0 indicates matched amplitude).',
  'direction-concordance': 'Agreement (or disagreement) in up- versus down-regulation sign between predicted and observed responses. Open a filled cell to verify polarity (higher-is-better agreement vs. lower-is-better opposite-direction fraction) and evidence.',
  'direction-reach': 'Largest fraction of observed ground-truth DEGs recoverable in a predicted-confidence prefix while maintaining sign concordance above a prespecified purity threshold.',
  'energy-distance': 'Distance-based two-sample discrepancy between predicted and observed cell distributions. Open a filled cell for feature space, implementation details, and evidence.',
  'explained-variance': 'Explained-variance score; unlike R², it does not penalize a constant prediction offset. Open a filled cell for the exact aggregation and evidence.',
  'fraction-within-relative-error': 'Proportion of evaluated features whose prediction falls within a prespecified relative-error tolerance of the observed value.',
  'importance-weighted-elbo': 'Multi-sample importance-weighted evidence lower bound (IWELBO) on conditional log-likelihood over held-out cells. Higher is better; open a filled cell for the exact generative likelihood.',
  'joint-nll': 'Mean negative log predictive density of held-out cells under a multivariate conditional or causal generative model. Lower is better.',
  mae: 'Metrics in this family (such as MAE and L1 distance) produce the same model ranking as mean absolute error when their stated normalization and evaluation set are fixed. Open a filled cell for the exact reported metric and formula.',
  'marginal-nll': 'Mean negative log density of observed values under independently modeled per-gene 1D marginal distributions. Open a filled cell for the exact distributional family and evidence.',
  'mean-relative-absolute-error': 'Mean across features of absolute error divided by a lower-bounded observed magnitude.',
  'mean-squared-relative-error': 'Mean across features of coordinate-wise squared relative errors.',
  mse: 'Metrics in this family (such as MSE, per-condition RMSE, Euclidean L2 distance, relative L2 error, linear-kernel MMD, and de-attenuated squared error) measure squared Euclidean discrepancy. Open a filled cell for the exact reported metric and formula.',
  'projection-slope': 'Uncentered orthogonal projection coefficient through the origin (1.0 indicates unbiased amplitude along the observed response vector).',
  r2: 'Standard coefficient of determination; may be negative. Open a filled cell for the exact aggregation and evidence.',
  'recall-at-k': 'Fraction of the observed truth set recovered among the top K predictions. Its truth-set denominator can differ from K.',
  'regression-slope': 'Centered ordinary least-squares slope of predicted values regressed on observed values (1.0 indicates unattenuated scale).',
  'relative-orthogonal-residual': 'Component of the prediction orthogonal to the observed response vector, normalized by target norm.',
  'retrieval-rank-mse': 'Observed-query identity retrieval ranking using squared-error / Euclidean distance among candidate perturbations. Open a filled cell for candidate pool, tie handling, and normalization details.',
  'retrieval-top1-mae': 'Top-1 observed-query identity retrieval accuracy using L1 / MAE distance among candidate perturbations.',
  'running-sum-enrichment': 'Maximum running-sum deviation (one-sided two-sample Kolmogorov–Smirnov enrichment statistic) of an observed feature set along a predicted ranking.',
  'sampling-corrected-panel-mse-ratio': 'Ratio of jackknife-debiased prediction MSE to jackknife-debiased control-shift MSE summed across held-out perturbations.',
  'set-intersection-count': 'Raw overlap count between variable-sized thresholded observed and predicted feature sets.',
  'set-overlap': 'Normalized overlap between observed and predicted sets when the exact denominator or cutoff convention is unspecified.',
  'sinkhorn-distance': 'Biased (or unpinned-debiasing) entropy-regularized optimal transport cost between cell distributions. Unlike Sinkhorn divergence, its self-distance is positive for nonzero regularization; open a filled cell for ground cost, regularization, and evidence.',
  'sinkhorn-divergence': 'Debiased entropic optimal transport divergence between cell distributions (zero when the distributions coincide). Open a filled cell for ground cost, regularization, and evidence.',
  'source-cell-retrieval-rank-mse': 'Normalized rank proximity of each generated perturbed cell to its paired input control cell among all control cells.',
  'standardized-set-specificity': 'Robust z-score comparing predicted effect magnitude on a target feature set against size-matched random background sets.',
  'top-prefix-overlap-auc': 'Average fractional prefix intersection across prefix depths of two perturbation rankings.',
  'topk-overlap': 'Intersection of independently selected observed and predicted top-K sets. It is usually divided by K; fixed-K counts differ only by a constant scale. The construction is symmetric and equals both precision and recall when both sets contain exactly K items.',
  'topk-precision': 'Fraction of the predicted top-K or effective predicted prefix that belongs to the observed truth set.',
  'transposed-retrieval-median-rank-mse': 'Prediction-query median retrieval rank using squared-error / Euclidean distance across candidate observed perturbations.',
  'transposed-retrieval-rank-mae': 'Prediction-query retrieval ranking using L1 / MAE distance: tests whether each predicted perturbation is closer to its matching observed perturbation than to other observed perturbations.',
  'transposed-retrieval-rank-mse': 'Prediction-query retrieval ranking using squared-error / Euclidean distance: tests whether each predicted perturbation is closer to its matching observed perturbation than to other observed perturbations. Open a filled cell for exact rank vs. accuracy formula and evidence.',
  'transposed-retrieval-top5-mse': 'Fraction of predicted perturbation profiles whose true matching observed perturbation ranks within the top 5 candidates under squared-error / Euclidean distance.',
  'unspecified-retrieval-rank-cosine': 'Continuous perturbation retrieval rank under cosine similarity/distance when primary sources do not resolve whether observed or predicted profiles serve as queries.',
}

export function displayToken(value = ''): string {
  const normalized = value.toLowerCase().replaceAll('_', '-')
  const direct = DISPLAY_LABELS[value] ?? NORMALIZED_DISPLAY_LABELS.get(normalized)
  if (direct) return direct
  const derivedRetrieval = formatDerivedRetrievalFamily(normalized)
  if (derivedRetrieval) return derivedRetrieval
  return value
    .replaceAll('_', ' ')
    .replaceAll('-', ' ')
    .split(/\s+/)
    .filter(Boolean)
    .map((token, index) => DISPLAY_TOKENS[token.toLowerCase()]
      ?? (index === 0 ? token.charAt(0).toUpperCase() + token.slice(1) : token.toLowerCase()))
    .join(' ')
}

export function formatRegistryLabel(id: string, registryLabel?: string): string {
  const direct = DISPLAY_LABELS[id] ?? NORMALIZED_DISPLAY_LABELS.get(id.toLowerCase().replaceAll('_', '-'))
  if (direct) return direct
  const cleaned = (registryLabel ?? '').trim()
  if (cleaned) {
    const normalizedId = id.replaceAll('_', ' ').replaceAll('-', ' ').trim().toLowerCase()
    const normalizedCleaned = cleaned.replaceAll('-', ' ').trim().toLowerCase()
    if (normalizedCleaned !== normalizedId) {
      return cleaned
    }
  }
  return displayToken(id)
}

export type DisplayLabelMode = 'compact' | 'expanded'

export type ProtocolDisplayField =
  | 'population'
  | 'space'
  | 'geneOtherStat'
  | 'embedTargetSpace'
  | 'expressionScale'
  | 'inputReferencePopulation'
  | 'centering'
  | 'referencePopulation'
  | 'referenceMatchingPolicy'
  | 'referenceMatchingFactor'
  | 'referencePairing'
  | 'referenceSampling'
  | 'featureSet'
  | 'featureRanking'
  | 'targetPolicy'
  | 'targetExclusionStage'
  | 'targetPolicyBackfill'
  | 'cellSampleSizePolicy'
  | 'weighting'
  | 'metricFamily'
  | 'comparisonAxis'
  | 'crossPerturbation'
  | 'crossPerturbationMethod'
  | 'discriminationDistanceMetric'
  | 'discriminationCandidatePool'
  | 'discriminationTieHandling'
  | 'discriminationRankDenominator'
  | 'codeReview'
  | 'discrepancyKind'
  | 'discrepancyRankingImpact'
  | 'weightSource'
  | 'aggregationWeightSource'
  | 'negativeReference'
  | 'deObject'
  | 'deTargetClass'
  | 'size'
  | 'interventionMechanism'
  | 'targetContextData'

type DisplayLabel = Readonly<{ compact: string; expanded: string }>
type FieldLabels = Readonly<Record<string, DisplayLabel>>
type OntologyVocabTerm = Readonly<{ compact: string; expanded?: string; atlas_filter_value?: string }>

const label = (compact: string, expanded = compact): DisplayLabel => ({ compact, expanded })

const ONTOLOGY_VOCABS = ontologyReferenceSource.vocabularies as Record<
  string,
  { terms: Record<string, OntologyVocabTerm> }
>
const ONTOLOGY_DISPLAY_VOCABS = (
  ontologyReferenceSource as {
    display_vocabularies?: Record<string, { terms: Record<string, OntologyVocabTerm> }>
  }
).display_vocabularies ?? {}

function vocabLabels(vocabId: string, extra: FieldLabels = {}): FieldLabels {
  const terms = ONTOLOGY_VOCABS[vocabId]?.terms ?? ONTOLOGY_DISPLAY_VOCABS[vocabId]?.terms ?? {}
  const entries: Record<string, DisplayLabel> = {}
  for (const [key, meta] of Object.entries(terms)) {
    const item = label(meta.compact, meta.expanded ?? meta.compact)
    entries[key] = item
    if (meta.atlas_filter_value && meta.atlas_filter_value !== key && !(meta.atlas_filter_value in terms)) {
      entries[meta.atlas_filter_value] = item
    }
  }
  return { ...entries, ...extra }
}

const comparisonAxisLabels = vocabLabels('comparison_axis')
const crossGroupLabels = vocabLabels('cross_perturbation_group')

/**
 * Reader-facing vocabulary for controlled protocol values, derived directly
 * from `content/ontology_reference.json` as the single source of truth so the
 * Atlas matrix, filters, drawers, and Technical Ontology Explorer stay in sync.
 */
export const PROTOCOL_DISPLAY_LABELS: Readonly<Record<ProtocolDisplayField, FieldLabels>> = {
  population: vocabLabels('population'),
  space: vocabLabels('space'),
  geneOtherStat: vocabLabels('gene_other_stat'),
  embedTargetSpace: vocabLabels('embed_target_space'),
  expressionScale: vocabLabels('expression_scale'),
  inputReferencePopulation: vocabLabels('input_reference_population'),
  centering: {
    uncentered: label('Uncentered'),
    'control-centered': label('Control-centered'),
    'pert-centered': label('Perturbation-centered'),
    other: label('Other', 'Other centering'),
  },
  referencePopulation: vocabLabels('reference_population'),
  referenceMatchingPolicy: vocabLabels('reference_matching_policy'),
  referenceMatchingFactor: vocabLabels('reference_matching_factors'),
  referencePairing: vocabLabels('reference_pairing'),
  referenceSampling: vocabLabels('reference_sampling'),
  featureSet: vocabLabels('feature_set'),
  featureRanking: {
    effect: label('Effect size'),
    significance: label('Statistical significance'),
    expression: label('Expression level'),
    other: label('Other', 'Other feature ranking'),
    '': label('N/A', 'Not applicable'),
  },
  targetPolicy: vocabLabels('target_gene_policy'),
  targetExclusionStage: vocabLabels('target_policy_exclusion_stage'),
  targetPolicyBackfill: vocabLabels('target_policy_backfill'),
  cellSampleSizePolicy: vocabLabels('cell_sample_size_policy'),
  weighting: vocabLabels('weighting'),
  metricFamily: vocabLabels('metric_family', {
    Other: label('Other metric family'),
  }),
  comparisonAxis: comparisonAxisLabels,
  crossPerturbation: {
    '': label('Per-condition'),
    'Per condition': label('Per-condition'),
    ...crossGroupLabels,
    'Perturbation Discrimination': crossGroupLabels.perturbation_discrimination,
    'Relational Structure': crossGroupLabels.relational_structure,
    'Effect Size': crossGroupLabels.effect_size,
    'Hit Retrieval': crossGroupLabels.hit_retrieval,
    across_conditions_per_feature: comparisonAxisLabels.across_conditions_per_feature,
    'Across Conditions Per Feature': comparisonAxisLabels.across_conditions_per_feature,
    across_conditions_and_features: comparisonAxisLabels.across_conditions_and_features,
    'Across Conditions And Features': comparisonAxisLabels.across_conditions_and_features,
    other: label('Other cross-condition', comparisonAxisLabels.other.expanded),
    Other: label('Other cross-condition', comparisonAxisLabels.other.expanded),
  },
  crossPerturbationMethod: vocabLabels('cross_perturbation_method'),
  discriminationDistanceMetric: vocabLabels('discrimination_distance_metric'),
  discriminationCandidatePool: vocabLabels('discrimination_candidate_pool'),
  discriminationTieHandling: vocabLabels('tie_handling'),
  discriminationRankDenominator: vocabLabels('discrimination_rank_denominator'),
  codeReview: vocabLabels('code_review_outcome'),
  discrepancyKind: vocabLabels('code_review_discrepancy_kinds'),
  discrepancyRankingImpact: vocabLabels('code_review_discrepancy_ranking_impact'),
  weightSource: vocabLabels('weight_source'),
  aggregationWeightSource: vocabLabels('aggregation_weight_source'),
  negativeReference: vocabLabels('negative_reference'),
  deObject: {
    'N/A': label('N/A', 'Not applicable'),
    'DE score': label('DE score', 'Differential-expression score'),
    'DE ranking': label('DE ranking', 'Differential-expression ranking'),
    'DEG set': label('DEG set', 'Differentially expressed gene set'),
    'DEG direction': label('DEG direction', 'Differential-expression direction'),
  },
  deTargetClass: vocabLabels('de_target_class'),
  size: vocabLabels('feature_k_bin', {
    'N/A': label('N/A', 'Not applicable'),
  }),
  interventionMechanism: vocabLabels('intervention_mechanism'),
  targetContextData: vocabLabels('target_context_data'),
}

export function hasProtocolDisplayLabel(field: ProtocolDisplayField, value: string): boolean {
  return Object.hasOwn(PROTOCOL_DISPLAY_LABELS[field], value)
}

export function protocolValueLabel(
  field: ProtocolDisplayField,
  value: string,
  mode: DisplayLabelMode = 'expanded',
): string {
  if (value === 'not_specified') return 'Not specified'
  const controlled = PROTOCOL_DISPLAY_LABELS[field][value]
  if (controlled) return controlled[mode]
  if (value === 'unknown') return 'Unknown'
  return displayToken(value)
}

export function bandValueLabel(field: keyof WideProtocol, value: string): string {
  if (field === 'metric') return displayToken(value)
  if (field === 'referencePopulation') return protocolValueLabel('referencePopulation', value, 'compact')
  if (field === 'metricFamily') return protocolValueLabel('metricFamily', value, 'compact')
  if (field === 'deObject') return protocolValueLabel('deObject', value, 'compact')
  if (field === 'crossPerturbation') return protocolValueLabel('crossPerturbation', value, 'compact')
  if (field === 'targetPolicy') return protocolValueLabel('targetPolicy', value, 'compact')
  if (field === 'population' || field === 'space' || field === 'featureSet' || field === 'size' || field === 'weighting') {
    return protocolValueLabel(field, value, 'compact')
  }
  return displayToken(value)
}

export function bandValueExpandedLabel(field: keyof WideProtocol, value: string): string {
  if (field === 'metric') return displayToken(value)
  if (field === 'referencePopulation') return protocolValueLabel('referencePopulation', value)
  if (field === 'metricFamily') return protocolValueLabel('metricFamily', value)
  if (field === 'deObject') return protocolValueLabel('deObject', value)
  if (field === 'crossPerturbation') return protocolValueLabel('crossPerturbation', value)
  if (field === 'targetPolicy') return protocolValueLabel('targetPolicy', value)
  if (field === 'population' || field === 'space' || field === 'featureSet' || field === 'size' || field === 'weighting') {
    return protocolValueLabel(field, value)
  }
  return displayToken(value)
}

const OBJECT_DESCRIPTIONS: Record<string, string> = {
  'Expression centroid': 'Compares one aggregate expression vector for each perturbation condition.',
  'Marginal distribution': 'Compares each gene or feature distribution separately across cells.',
  'Joint distribution': 'Compares multivariate cell-state distributions while retaining dependencies between features.',
  'Differential expression': 'Compares differential-expression scores, rankings, sets, or directions.',
  'Cell composition': 'Compares proportions of cell types or states; documented exceptions may temporarily encode unconstrained population abundance here.',
}

const REPRESENTATION_DESCRIPTIONS: Record<string, string> = {
  pseudobulk: 'One pseudobulk or centroid vector represents each perturbation condition.',
  single_cell: 'The evaluation retains the collection of individual cells for each condition.',
  differential_expression: 'The evaluated representation consists of differential-expression results.',
  cell_composition: 'The evaluated representation consists of cell-type or cell-state proportions; documented exceptions may temporarily encode unconstrained population abundance here.',
  gene_var: 'One per-gene variance or standard-deviation vector represents expression variability across cells in a condition.',
  gene_other_stat: 'One per-gene non-mean, non-variance summary vector (sample skewness, excess kurtosis, or zero-expression cell count) represents each perturbation condition.',
}

export function bandValueDescription(field: keyof WideProtocol, value: string): string {
  if (field === 'metricFamily') return OBJECT_DESCRIPTIONS[value] ?? 'Evaluated biological or statistical object.'
  if (field === 'metric') {
    return METRIC_DESCRIPTIONS[value]
      ?? METRIC_DESCRIPTIONS[value.toLowerCase()]
      ?? `${bandValueLabel(field, value)} groups related metric implementations in the matrix. Open a filled cell for the exact formula and supporting evidence.`
  }
  if (field === 'population') return REPRESENTATION_DESCRIPTIONS[value] ?? 'Population-level object supplied to the metric.'
  if (field === 'deObject') return ({
    'N/A': 'This column does not evaluate a differential-expression object.',
    'DE score': 'Evaluates continuous differential-expression evidence or effect scores.',
    'DE ranking': 'Evaluates an ordered list of genes.',
    'DEG set': 'Evaluates a binary or top-K set of differentially expressed genes.',
    'DEG direction': 'Evaluates up- versus down-regulation classes.',
  } as Record<string, string>)[value] ?? 'Differential-expression object evaluated by this protocol.'
  if (field === 'crossPerturbation') return value === 'Per condition'
    ? 'Scores each perturbation condition independently before any reporting aggregation.'
    : `${bandValueLabel(field, value)} jointly relates responses from multiple perturbations.`
  if (field === 'size') {
    if (value === 'N/A') return 'No top-K feature count defines this display bin.'
    if (value === 'truth-set-sized') {
      return 'Uses the observed truth-set size (number of observed differentially expressed genes) as the comparison feature count. Open a filled cell for the exact selection rule.'
    }
    if (value === 'variable') {
      return 'Uses a variable feature count across perturbations or datasets. Open a filled cell for the exact count and selection rule.'
    }
    return `Groups evaluations whose selected feature count falls in the ${bandValueLabel(field, value)} range. Open a filled cell for the exact count and selection rule.`
  }
  if (field === 'referencePopulation') return `Uses ${bandValueExpandedLabel(field, value).toLowerCase()} as the response reference population.`
  if (field === 'featureSet') return `Evaluates the ${bandValueExpandedLabel(field, value)} feature-set family. Open a filled cell for the exact selection rule.`
  if (field === 'targetPolicy') return value === 'ordinary'
    ? 'Target genes enter the comparison feature panel ordinarily without special exclusion or forced inclusion; protocols with unspecified target-gene handling are grouped here in the matrix. Open a filled cell for paper-level evidence.'
    : `Uses the ${bandValueExpandedLabel(field, value).toLowerCase()} target-gene policy. Open a filled cell for scope, ordering, and evidence.`
  if (field === 'space') return `Compares responses in ${bandValueExpandedLabel(field, value)}.`
  if (field === 'weighting') return value === 'unweighted'
    ? 'Every evaluated feature contributes equally without feature weights.'
    : 'Features receive unequal weights. Open a filled cell for the weight source and transformation.'
  return 'Readable matrix display bin.'
}

export function interventionCompositionKeys(context: ProtocolContext): string[] {
  try {
    const parsed = JSON.parse(context.intervention_compositions) as Array<Record<string, number>>
    return parsed.map((composition) => Object.entries(composition)
      .sort(([left], [right]) => left.localeCompare(right))
      .map(([kind, count]) => `${kind}:${count}`)
      .join('+'))
  } catch {
    return []
  }
}

export function interventionLabel(key: string): string {
  const components = Object.fromEntries(key.split('+').map((item) => {
    const [kind, count] = item.split(':')
    return [kind, Number(count)]
  }))
  const entries = Object.entries(components)
  if (entries.length > 1) {
    return entries.map(([kind, count]) => {
      if (kind === 'chemical') return `${count} ${count === 1 ? 'compound' : 'compounds'}`
      if (kind === 'genetic') return `${count} ${count === 1 ? 'gene' : 'genes'}`
      if (kind === 'biological') return `${count} biological`
      return `${count} ${kind}`
    }).join(' + ')
  }
  const [kind, count] = entries[0] ?? ['intervention', 1]
  if (kind === 'genetic') return count === 1 ? 'Single-gene perturbation' : count === 2 ? 'Two-gene perturbation' : `${count}-gene perturbation`
  if (kind === 'chemical') return count === 1 ? 'Single compound' : count === 2 ? 'Two-compound combination' : `${count}-compound combination`
  if (kind === 'biological') return count === 1 ? 'Biological perturbation' : `${count}-component biological perturbation`
  return formatToken(key)
}

export function targetContextDataLabel(value: string): string {
  return protocolValueLabel('targetContextData', value, 'expanded')
}

export function contextHasIntervention(context: ProtocolContext, key: string): boolean {
  return interventionCompositionKeys(context).includes(key)
}

export function taskKey(context: ProtocolContext): string {
  return `${interventionCompositionKeys(context).join('|')}::${context.target_context_data}`
}

export function taskLabel(key: string): string {
  const [compositions, target] = key.split('::')
  return `${compositions.split('|').map(interventionLabel).join(' / ')} · ${targetContextDataLabel(target)}`
}

export function eligibleDatasets(
  datasets: Dataset[], contexts: ProtocolContext[], protocolsById: Map<string, Protocol>,
  minimumPapers = MIN_DATASET_PAPERS, intervention = '',
): Dataset[] {
  const papersByDataset = new Map<string, Set<string>>()
  for (const context of contexts) {
    if (!protocolsById.get(context.protocol_id)?.matrix_column) continue
    if (intervention && !contextHasIntervention(context, intervention)) continue
    const papers = papersByDataset.get(context.dataset) ?? new Set<string>()
    papers.add(context.paper)
    papersByDataset.set(context.dataset, papers)
  }
  return datasets.filter((dataset) =>
    (papersByDataset.get(dataset.id)?.size ?? 0) >= minimumPapers,
  )
}

export function eligibleDatasetsForInterventions(
  datasets: Dataset[], contexts: ProtocolContext[], protocolsById: Map<string, Protocol>,
  interventions: Set<string>, minimumPapers = 1,
): Dataset[] {
  if (interventions.size === 0) return []
  const papersByDataset = new Map<string, Set<string>>()
  for (const context of contexts) {
    if (!protocolsById.get(context.protocol_id)?.matrix_column) continue
    if (![...interventions].some((value) => contextHasIntervention(context, value))) continue
    const papers = papersByDataset.get(context.dataset) ?? new Set<string>()
    papers.add(context.paper)
    papersByDataset.set(context.dataset, papers)
  }
  return datasets.filter((dataset) =>
    (papersByDataset.get(dataset.id)?.size ?? 0) >= minimumPapers,
  )
}

export function availableInterventionKeys(
  contexts: ProtocolContext[], protocolsById: Map<string, Protocol>,
): string[] {
  const papersByIntervention = new Map<string, Set<string>>()
  for (const context of contexts) {
    if (!protocolsById.get(context.protocol_id)?.matrix_column) continue
    for (const key of interventionCompositionKeys(context)) {
      const papers = papersByIntervention.get(key) ?? new Set<string>()
      papers.add(context.paper)
      papersByIntervention.set(key, papers)
    }
  }
  return [...papersByIntervention]
    .sort(([leftKey, leftPapers], [rightKey, rightPapers]) =>
      rightPapers.size - leftPapers.size || interventionLabel(leftKey).localeCompare(interventionLabel(rightKey)),
    )
    .map(([key]) => key)
}

export function availableTaskKeys(
  contexts: ProtocolContext[], dataset: string, protocolsById: Map<string, Protocol>,
): string[] {
  const papersByTask = new Map<string, Set<string>>()
  for (const context of contexts) {
    if (context.dataset !== dataset || !protocolsById.get(context.protocol_id)?.matrix_column) continue
    const key = taskKey(context)
    const papers = papersByTask.get(key) ?? new Set<string>()
    papers.add(context.paper)
    papersByTask.set(key, papers)
  }
  return [...papersByTask]
    .sort(([leftKey, leftPapers], [rightKey, rightPapers]) =>
      rightPapers.size - leftPapers.size || taskLabel(leftKey).localeCompare(taskLabel(rightKey)),
    )
    .map(([key]) => key)
}

export function tierMatches(value: string, tier: ReportingTier): boolean {
  if (tier === 'main') return value === 'main'
  if (tier === 'supplementary') return value === 'supplementary'
  // The combined view is deliberately the no-tier-restriction view. Many
  // contexts predate tier curation and must remain inspectable rather than
  // silently disappearing from the atlas.
  return true
}

function visibleTargetPolicy(value: string): string {
  return !value || value === 'unspecified' ? 'ordinary' : value
}

export function visibleIdentity(protocol: Protocol): string {
  return protocol.matrix_column.replace(/(^|__)target-unspecified(?=__|$)/, '$1target-ordinary')
}

export function metricFamily(protocol: Protocol): string {
  return ({
    centroid: 'Expression centroid',
    marginal_distribution: 'Marginal distribution',
    joint_distribution: 'Joint distribution',
    differential_expression: 'Differential expression',
    composition: 'Cell composition',
  } as Record<string, string>)[protocol.metric_family] ?? 'Other'
}

function deObject(protocol: Protocol): string {
  if (protocol.metric_family !== 'differential_expression' && protocol.population !== 'differential_expression') {
    return 'N/A'
  }
  if (!protocol.de_definition) return 'N/A'
  try {
    const value = JSON.parse(protocol.de_definition) as { evaluated_object?: string }
    return ({
      continuous_score: 'DE score', continuous_evidence: 'DE score', ranked_genes: 'DE ranking',
      top_k_set: 'DEG set', binary_calls: 'DEG set', signed_classes: 'DEG direction',
    } as Record<string, string>)[value.evaluated_object ?? ''] ?? 'Pending evidence review'
  } catch {
    return 'Pending evidence review'
  }
}

export const CROSS_CONDITION_AXES = new Set([
  'across_conditions',
  'across_conditions_per_feature',
  'across_conditions_and_features',
  'other',
])

export function wideProtocol(protocol: Protocol): WideProtocol {
  const featureSet = protocol.feature_set
  const crossPerturbation = protocol.cross_perturbation_group
    ? formatToken(protocol.cross_perturbation_group)
    : protocol.comparison_axis && CROSS_CONDITION_AXES.has(protocol.comparison_axis)
      ? formatToken(protocol.comparison_axis)
      : 'Per condition'
  return {
    id: visibleIdentity(protocol),
    metricFamily: metricFamily(protocol),
    metric: protocol.wide_display_family || protocol.metric_canonical,
    population: protocol.population,
    referencePopulation: formatToken(protocol.reference_population || 'none'),
    featureSet,
    targetPolicy: visibleTargetPolicy(protocol.target_gene_policy),
    size: featureSet === 'all' ? 'N/A' : (protocol.feature_k_bin || 'N/A'),
    space: protocol.space === 'foundation_model' ? 'nonlinear_latent' : protocol.space,
    weighting: protocol.weighting === 'weighted' ? 'weighted' : 'unweighted',
    deObject: deObject(protocol),
    crossPerturbation,
    prevalence: 0,
  }
}

export function wideProtocolTitle(protocol: Protocol): string {
  const wide = wideProtocol(protocol)
  const feature = wide.size === 'N/A'
    ? protocolValueLabel('featureSet', wide.featureSet)
    : `${protocolValueLabel('featureSet', wide.featureSet)} (${protocolValueLabel('size', wide.size, 'compact')})`
  return [
    displayToken(wide.metric),
    protocolValueLabel('population', wide.population),
    protocolValueLabel('centering', protocol.centering),
    feature,
    protocolValueLabel('space', wide.space),
  ].filter(Boolean).join(' · ')
}

export function wideProtocolDisplayTitle(protocol: WideProtocol): string {
  const feature = protocol.size === 'N/A'
    ? protocolValueLabel('featureSet', protocol.featureSet)
    : `${protocolValueLabel('featureSet', protocol.featureSet)} (${protocolValueLabel('size', protocol.size, 'compact')})`
  return [
    displayToken(protocol.metric),
    protocolValueLabel('population', protocol.population),
    feature,
    protocolValueLabel('space', protocol.space),
  ].filter(Boolean).join(' · ')
}

export function cellKey(paperId: string, wideProtocolId: string): string {
  return `${paperId}\u0000${wideProtocolId}`
}

export function buildCells(
  contexts: ProtocolContext[], protocolsById: Map<string, Protocol>,
): Map<string, MatrixCell> {
  const cells = new Map<string, MatrixCell>()
  for (const context of contexts) {
    const protocol = protocolsById.get(context.protocol_id)
    if (!protocol?.matrix_column) continue
    const wideProtocolId = visibleIdentity(protocol)
    const key = cellKey(context.paper, wideProtocolId)
    const cell = cells.get(key) ?? {
      paperId: context.paper, wideProtocolId, protocolIds: [], contextIds: [],
    }
    if (!cell.protocolIds.includes(protocol.protocol_id)) cell.protocolIds.push(protocol.protocol_id)
    if (!cell.contextIds.includes(context.protocol_context_id)) cell.contextIds.push(context.protocol_context_id)
    cells.set(key, cell)
  }
  return cells
}

export function sortPapers(papers: Paper[]): Paper[] {
  const roleIndex = new Map(VISIBLE_ROLE_ORDER.map((role, index) => [role, index]))
  return [...papers].sort((left, right) => {
    const role = (roleIndex.get(visiblePublicationRole(left.publication_role)) ?? 99)
      - (roleIndex.get(visiblePublicationRole(right.publication_role)) ?? 99)
    if (role) return role
    const date = left.sort_date.localeCompare(right.sort_date)
    if (date) return date
    return left.authors_display.localeCompare(right.authors_display)
  })
}

export function compareBandValues(field: keyof WideProtocol, left: string, right: string): number {
  if (field === 'metric') {
    return bandValueExpandedLabel('metric', left).localeCompare(bandValueExpandedLabel('metric', right))
      || left.localeCompare(right)
  }
  const order = BAND_VALUE_ORDER[field]
  if (order) {
    const leftIndex = order.indexOf(left)
    const rightIndex = order.indexOf(right)
    const leftRank = leftIndex === -1 ? order.length : leftIndex
    const rightRank = rightIndex === -1 ? order.length : rightIndex
    if (leftRank !== rightRank) return leftRank - rightRank
  }
  return left.localeCompare(right)
}

export function sortWideProtocols(
  protocols: WideProtocol[],
  grouping: ColumnGrouping = 'representation-first',
): WideProtocol[] {
  const groupIndex = new Map(METRIC_FAMILY_ORDER.map((group, index) => [group, index]))
  const order = bandOrderForGrouping(grouping)
  const metricPopularity = new Map<string, number>()
  if (grouping === 'metric-grouped') {
    for (const protocol of protocols) {
      const key = `${protocol.population}\u0000${protocol.metricFamily}\u0000${protocol.metric}`
      metricPopularity.set(key, (metricPopularity.get(key) ?? 0) + Math.max(1, protocol.prevalence))
    }
  }
  return [...protocols].sort((left, right) => {
    for (const field of order) {
      if (field === 'metric') {
        const group = (groupIndex.get(left.metricFamily) ?? 99) - (groupIndex.get(right.metricFamily) ?? 99)
        if (group) return group
        if (grouping === 'metric-grouped') {
          const leftKey = `${left.population}\u0000${left.metricFamily}\u0000${left.metric}`
          const rightKey = `${right.population}\u0000${right.metricFamily}\u0000${right.metric}`
          const popDiff = (metricPopularity.get(rightKey) ?? 0) - (metricPopularity.get(leftKey) ?? 0)
          if (popDiff) return popDiff
        }
      } else if (field === 'deObject' && grouping === 'representation-first') {
        const group = (groupIndex.get(left.metricFamily) ?? 99) - (groupIndex.get(right.metricFamily) ?? 99)
        if (group) return group
      }
      const comparison = compareBandValues(field, String(left[field]), String(right[field]))
      if (comparison) return comparison
    }
    if (left.prevalence !== right.prevalence) return right.prevalence - left.prevalence
    return left.id.localeCompare(right.id)
  })
}

export function paperLabel(paper: Paper): string {
  if (paper.publication_role === 'competition') {
    return `${challengeName(paper)} (${paper.year ?? 'n.d.'})`
  }
  const firstAuthor = paper.authors[0]?.split(' ').at(-1) || paper.paper
  return `${firstAuthor} et al. (${paper.year ?? 'n.d.'})`
}

function firstAuthorSurname(paper: Paper): string {
  return paper.authors[0]?.split(' ').at(-1) || paper.paper
}

const MODEL_NAME_OVERRIDES: Record<string, string> = {
  adaPert: 'AdaPert',
  cellot: 'CellOT',
  dynamo: 'Dynamo',
  garm: 'GARM',
  hoEMBERContextualizedGene2026: 'EMBER',
  huangPredictingSinglecellCellular2024: 'cycleCDR',
  luoDirectionConstrained2025: 'DC-DSB',
  martensEnhancingGenerativePerturbation2024a: 'GP+LLM',
  pallaTabularFoundationModels2026: 'TabPFN/TabICL',
  ramakrishnanModelingGeneExpression2025: 'MLP+Hist',
  sunRethinkingPerturbationPrediction2026: 'MV/kNN',
  tanBioDSNN2025: 'BioDSNN',
  perturbGraph: 'PerturbGraph',
  'x-pert': 'X-Pert',
}

function challengeName(paper: Paper): string {
  return paper.display_name
    || paper.title.split(':', 1)[0].trim()
    || firstAuthorSurname(paper)
}

function modelName(paper: Paper): string {
  if (MODEL_NAME_OVERRIDES[paper.paper]) return MODEL_NAME_OVERRIDES[paper.paper]

  const normalizedId = paper.paper.toLowerCase().replace(/[^a-z0-9]/g, '')
  const titleTokens = paper.title.match(/[A-Za-z0-9]+(?:[-+][A-Za-z0-9]+)*/g) ?? []
  const titleSpelling = titleTokens.find((token) => (
    token.toLowerCase().replace(/[^a-z0-9]/g, '') === normalizedId
  ))
  if (titleSpelling) return titleSpelling

  const titlePrefix = paper.title.split(':', 1)[0].trim()
  if (paper.title.includes(':') && titlePrefix.length <= 28) return titlePrefix

  // Most curated model-paper identifiers are already the model name. Long
  // author-year citekeys are not, so they fall back to the author's surname
  // until the public paper registry gains an explicit model-name field.
  if (!/\d{4}/.test(paper.paper) && paper.paper.length <= 28) return paper.paper
  return firstAuthorSurname(paper)
}

export function matrixPaperLabel(paper: Paper): string {
  let label: string
  if (paper.publication_role === 'benchmark_paper') label = firstAuthorSurname(paper)
  else if (paper.publication_role === 'model_paper' || paper.publication_role === 'model_release') label = modelName(paper)
  else if (paper.publication_role === 'competition') label = challengeName(paper)
  else label = /\d{4}/.test(paper.paper) ? firstAuthorSurname(paper) : displayToken(paper.paper)
  return `${label} (${paper.year ?? 'n.d.'})`
}

