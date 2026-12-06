// Small, cohesive calm palette designed for both light and dark themes so the
// matrix cells remain the visual focal point.
const BLUE = '#5B8DB8'
const TEAL = '#4F9A88'
const SAGE = '#6A9478'
const AMBER = '#C68B4B'
const CORAL = '#C56B6B'
const CORAL_STRONG = '#D45A5A'
const PLUM = '#8B74A8'
const NEUTRAL = '#7C8E9B'

export const COLORS: Record<string, Record<string, string>> = {
  metricGroup: {
    'Expression centroid': BLUE,
    'Marginal distribution': PLUM,
    'Joint distribution': CORAL,
    'Differential expression': AMBER,
    'Cell composition': TEAL,
    Other: NEUTRAL,
    correlation: BLUE,
    error: AMBER,
    'direction/classification': TEAL,
    'DE retrieval': CORAL,
    distribution: PLUM,
    'identity retrieval': BLUE,
    'cross-perturbation': PLUM,
    other: NEUTRAL,
  },
  population: {
    pseudobulk: BLUE,
    differential_expression: AMBER,
    single_cell: TEAL,
    cell_composition: PLUM,
    gene_var: CORAL,
    gene_other_stat: SAGE,
    other: NEUTRAL,
  },
  referencePopulation: {
    none: NEUTRAL,
    None: NEUTRAL,
    control: BLUE,
    controls: BLUE,
    Control: BLUE,
    training_perturbations: TEAL,
    perturbations: TEAL,
    'Training Perturbations': TEAL,
    additive_single_perturbations: PLUM,
    'Additive Single Perturbations': PLUM,
    other: NEUTRAL,
    Other: NEUTRAL,
  },
  featureSet: {
    all: NEUTRAL,
    deg: AMBER,
    hvg: BLUE,
    heg: PLUM,
    curated: CORAL,
    other: NEUTRAL,
  },
  deObject: {
    'N/A': NEUTRAL,
    'DE score': AMBER,
    'DE ranking': TEAL,
    'DEG set': BLUE,
    'DEG direction': CORAL,
    'Pending evidence review': NEUTRAL,
  },
  crossPerturbation: {
    'Per condition': BLUE,
    'Perturbation Discrimination': PLUM,
    'Relational Structure': TEAL,
    'Effect Size': AMBER,
    'Effect Size Agreement': AMBER,
    'Hit Retrieval': CORAL,
    'Across Conditions Per Feature': AMBER,
    'Across Conditions And Features': NEUTRAL,
    Other: NEUTRAL,
  },
  size: {
    'N/A': NEUTRAL,
    '1-50': '#8A9CA8',
    '51-250': '#778B99',
    '251-1000': '#647988',
    '>1000': '#516777',
    variable: '#6E8290',
    'truth-set-sized': '#6E8290',
  },
  space: {
    gene_expression: BLUE,
    pca: PLUM,
    nonlinear_latent: CORAL,
    foundation_model: TEAL,
    biological_program: AMBER,
    other: NEUTRAL,
    not_applicable: NEUTRAL,
  },
  weighting: {
    unweighted: NEUTRAL,
    weighted: AMBER,
  },
  targetPolicy: {
    ordinary: BLUE,
    exclude_own_target: CORAL,
    exclude_all_panel_targets: CORAL_STRONG,
    force_include_target: TEAL,
    not_applicable: NEUTRAL,
    unspecified: NEUTRAL,
  },
}

export const TAXONOMY_COLORS = {
  representation: '#6A51A3',
  representationInput: '#3F007D',
  metric: '#0072B2',
  crossPerturbation: '#C2A5CF',
  reporting: '#8C6D31',
} as const

export type BandTone = 'normal' | 'recessed' | 'unspecified'

export function bandValueTone(value: string): BandTone {
  if (
    value === 'N/A'
    || value === 'not_applicable'
    || value === 'all'
    || value === 'unweighted'
  ) {
    return 'recessed'
  }
  if (value === 'unspecified' || value === 'Pending evidence review') return 'unspecified'
  return 'normal'
}

export function colorFor(field: string, value: string): string {
  return COLORS[field]?.[value] ?? NEUTRAL
}
