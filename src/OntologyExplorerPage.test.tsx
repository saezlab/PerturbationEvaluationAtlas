import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import { OntologyExplorerView } from './OntologyExplorerPage'
import type { OntologyReferenceData } from './ontologyReferenceTypes'

const fixture = JSON.parse(
  readFileSync(resolve(process.cwd(), 'public/data/ontology_reference.json'), 'utf8'),
) as OntologyReferenceData

const curatedSource = JSON.parse(
  readFileSync(resolve(process.cwd(), 'content/ontology_reference.json'), 'utf8'),
) as {
  vocabularies: Record<string, { field_path: string; terms: Record<string, { compact: string; expanded: string; atlas_filter_value?: string }> }>
}

const isV4PublicSnapshot =
  fixture.matrix_bands
    .find((band) => band.key === 'population')
    ?.values.some((item) => item.value === 'pseudobulk') ?? false

const scopedMetricsFixture: OntologyReferenceData = {
  ...fixture,
  summary: {
    ...fixture.summary,
    reported_metric_names: 245,
    canonical_metrics: 4,
    wide_display_families: 3,
  },
  metric_hierarchy: {
    wide_display_families: [
      {
        id: 'mse',
        label: 'Mean squared error (MSE)',
        scope_kind: 'within_or_general',
        framework_page: 'l2-mse',
        canonical_metrics: ['mse', 'rmse'],
        protocol_count: 120,
        paper_count: 50,
        per_condition_protocol_count: 110,
        per_condition_paper_count: 48,
        cross_condition_protocol_count: 10,
        cross_condition_paper_count: 6,
        cross_condition_modes: ['across_conditions_and_features'],
        cross_perturbation_only: false,
      },
      {
        id: 'specificity',
        label: 'Specificity (true negative rate)',
        scope_kind: 'within_or_general',
        framework_page: null,
        canonical_metrics: ['specificity'],
        protocol_count: 2,
        paper_count: 2,
        per_condition_protocol_count: 0,
        per_condition_paper_count: 0,
        cross_condition_protocol_count: 2,
        cross_condition_paper_count: 2,
        cross_condition_modes: ['across_conditions_and_features'],
        cross_perturbation_only: true,
      },
      {
        id: 'transposed-retrieval-top5-mse',
        label: 'Top-K retrieval accuracy',
        scope_kind: 'cross_perturbation',
        framework_page: 'retrieval-based-evaluation',
        canonical_metrics: ['topk_retrieval_accuracy'],
        protocol_count: 3,
        paper_count: 2,
        per_condition_protocol_count: 0,
        per_condition_paper_count: 0,
        cross_condition_protocol_count: 3,
        cross_condition_paper_count: 2,
        cross_condition_modes: ['perturbation_discrimination'],
        cross_perturbation_only: true,
      },
    ],
    canonical_metrics: [
      {
        id: 'mse',
        label: 'Mean squared error (MSE)',
        definition: 'Arithmetic mean of squared coordinate errors (1/d) sum_g (y_hat_g - y_g)^2.',
        default_orientation: 'lower_is_better',
        scope_kind: 'within_or_general',
        wide_display_derivation: 'registry',
        wide_display_families: ['mse'],
        protocol_count: 80,
        paper_count: 40,
        per_condition_protocol_count: 72,
        per_condition_paper_count: 38,
        cross_condition_protocol_count: 8,
        cross_condition_paper_count: 5,
        cross_condition_modes: ['across_conditions_and_features'],
        cross_perturbation_only: false,
        reported_names: ['MSE'],
        framework_page: 'l2-mse',
      },
      {
        id: 'rmse',
        label: 'Root mean squared error (RMSE)',
        definition: 'Square root of mean squared coordinate error.',
        default_orientation: 'lower_is_better',
        scope_kind: 'within_or_general',
        wide_display_derivation: 'registry',
        wide_display_families: ['mse'],
        protocol_count: 40,
        paper_count: 20,
        per_condition_protocol_count: 38,
        per_condition_paper_count: 19,
        cross_condition_protocol_count: 2,
        cross_condition_paper_count: 1,
        cross_condition_modes: ['across_conditions_and_features'],
        cross_perturbation_only: false,
        reported_names: ['RMSE'],
        framework_page: 'rmse',
      },
      {
        id: 'specificity',
        label: 'Specificity (true negative rate)',
        definition: 'Fraction TN / (TN + FP) of observed negative items correctly called negative.',
        default_orientation: 'higher_is_better',
        scope_kind: 'within_or_general',
        wide_display_derivation: 'registry',
        wide_display_families: ['specificity'],
        protocol_count: 2,
        paper_count: 2,
        per_condition_protocol_count: 0,
        per_condition_paper_count: 0,
        cross_condition_protocol_count: 2,
        cross_condition_paper_count: 2,
        cross_condition_modes: ['across_conditions_and_features'],
        cross_perturbation_only: true,
        reported_names: ['Specificity'],
        framework_page: null,
      },
      {
        id: 'topk_retrieval_accuracy',
        label: 'Top-K retrieval accuracy',
        definition: 'Fraction of perturbations whose true matching profile appears within the top K nearest candidate perturbations.',
        default_orientation: 'higher_is_better',
        scope_kind: 'cross_perturbation',
        wide_display_derivation: 'perturbation_discrimination',
        wide_display_families: ['transposed-retrieval-top5-mse'],
        protocol_count: 3,
        paper_count: 2,
        per_condition_protocol_count: 0,
        per_condition_paper_count: 0,
        cross_condition_protocol_count: 3,
        cross_condition_paper_count: 2,
        cross_condition_modes: ['perturbation_discrimination'],
        cross_perturbation_only: true,
        reported_names: ['Top-5 centroid accuracy'],
        framework_page: 'retrieval-based-evaluation',
      },
    ],
  },
}

describe('OntologyExplorerView', () => {
  it('defines uniform lowercase v4 DB tokens and new vocabularies in content/ontology_reference.json', () => {
    expect(Object.keys(curatedSource.vocabularies.population.terms)).toEqual([
      'pseudobulk', 'single_cell', 'differential_expression', 'cell_composition', 'gene_var', 'gene_other_stat',
    ])
    expect(curatedSource.vocabularies.population.terms.gene_var.expanded).toBe('Gene variance / SD (VAR)')
    expect(curatedSource.vocabularies.population.terms.gene_other_stat.compact).toBe('STAT')
    expect(Object.keys(curatedSource.vocabularies.space.terms)).toEqual([
      'gene_expression', 'pca', 'nonlinear_latent', 'foundation_model', 'biological_program', 'other', 'not_applicable',
    ])
    expect(curatedSource.vocabularies.space.terms.foundation_model.atlas_filter_value).toBe('nonlinear_latent')
    expect(Object.keys(curatedSource.vocabularies.feature_set.terms)).toEqual([
      'all', 'hvg', 'heg', 'deg', 'curated', 'other',
    ])
    expect(curatedSource.vocabularies.weighting.field_path).toBe('feature_weighting.scheme')
    expect(Object.keys(curatedSource.vocabularies.weighting.terms)).toEqual(['unweighted', 'weighted'])
    expect(Object.keys(curatedSource.vocabularies.gene_other_stat.terms)).toEqual([
      'skewness', 'excess_kurtosis', 'zero_count',
    ])
    expect(curatedSource.vocabularies.representation_operation.terms.compute_gene_other_stat).toBeDefined()
    expect(curatedSource.vocabularies.aggregation_weight_source.field_path).toBe(
      'reporting_pipelines[].steps[].weight_source',
    )
    expect(curatedSource.vocabularies.negative_reference.terms.additive_single_perturbations).toBeDefined()
    expect(curatedSource.vocabularies.cross_perturbation_method.terms.unspecified_query_rank).toBeDefined()
  })

  it('renders the entity model with design rationale by default', () => {
    const html = renderToStaticMarkup(<OntologyExplorerView data={fixture} />)
    expect(html).toContain('Evaluation-protocol ontology')
    expect(html).toContain('Schema v4.0')
    expect(html).toContain('ScholarlyRecord')
    expect(html).toContain('AtomicProtocol')
    expect(html).toContain('DEConstruction')
    expect(html).toContain('ReportingPipeline')
    expect(html).not.toContain('onto-hero-stats')
  })

  it('renders strictly canonical controlled vocabularies without derived matrix display bins', () => {
    const html = renderToStaticMarkup(
      <OntologyExplorerView data={fixture} initialSection="vocabularies" />,
    )
    expect(html).toContain('Controlled vocabularies')
    expect(html).toContain('exclude_own_target')
    expect(html).toContain('perturbation_responses_available')
    expect(html).toContain('{observed,predicted}_representation.input_state.reference_population')
    expect(html).toContain('obs ·')
    expect(html).toContain('Schema-permitted values with 0 curated protocols')
    expect(html).not.toContain('Matrix band</span>')
    expect(html).not.toContain('id="vocab-feature_k_bin"')
    expect(html.indexOf('id="vocab-reference_population"')).toBeLessThan(
      html.indexOf('id="vocab-input_reference_population"'),
    )
  })

  it('renders the dedicated Atlas matrix projection tab with display collapses and deep links', () => {
    const html = renderToStaticMarkup(
      <OntologyExplorerView data={fixture} initialSection="matrix" />,
    )
    expect(html).toContain('<h2 id="onto-matrix-heading">Atlas matrix projection</h2>')
    expect(html).toContain('Nine readable header bands')
    expect(html).toContain('1:1 projection')
    expect(html).toContain('Many-to-1 projection')
    expect(html).toContain('policy in {&quot;ordinary&quot;, &quot;unspecified&quot;}')
    expect(html).toContain('evaluated_object in {&quot;binary_calls&quot;, &quot;top_k_set&quot;}')
    expect(html).toContain('derived feature_k_bin from comparison_features.k')
    expect(html).toContain('#/atlas?intervention=all&amp;size=1-50')
    if (isV4PublicSnapshot) {
      expect(html).toContain('space in {&quot;nonlinear_latent&quot;, &quot;foundation_model&quot;}')
      expect(html).toContain('#/atlas?intervention=all&amp;population=differential_expression')
    }
  })

  it('separates Profile/distribution/set metrics from Cross-perturbation metrics, shows definitions, and replaces misleading Cross-condition badges', () => {
    const hierarchyHtml = renderToStaticMarkup(
      <OntologyExplorerView data={scopedMetricsFixture} initialSection="metrics" />,
    )
    expect(hierarchyHtml).toContain('Metric registry &amp; matrix families')
    expect(hierarchyHtml).toContain('aria-label="Metric evaluation scope"')
    expect(hierarchyHtml).toContain('Profile, distribution &amp; set comparison metrics')
    expect(hierarchyHtml).toContain('Cross-perturbation retrieval &amp; relational metrics')
    expect(hierarchyHtml).not.toContain('onto-scope-chip')
    expect(hierarchyHtml).not.toContain('<details class="onto-wide-card" open')

    const profileSectionIdx = hierarchyHtml.indexOf('Profile, distribution &amp; set comparison metrics')
    const specificityIdx = hierarchyHtml.indexOf('<code>specificity</code>')
    const crossSectionIdx = hierarchyHtml.indexOf('Cross-perturbation retrieval &amp; relational metrics')
    const retrievalIdx = hierarchyHtml.indexOf('<code>transposed-retrieval-top5-mse</code>')
    expect(profileSectionIdx).toBeGreaterThan(-1)
    expect(specificityIdx).toBeGreaterThan(profileSectionIdx)
    expect(specificityIdx).toBeLessThan(crossSectionIdx)
    expect(retrievalIdx).toBeGreaterThan(crossSectionIdx)

    // Mathematical definitions rendered directly inside canonical metric cards
    expect(hierarchyHtml).toContain('Square root of mean squared coordinate error.')
    expect(hierarchyHtml).toContain('Fraction TN / (TN + FP) of observed negative items correctly called negative.')

    // Breakdown pills and cross-condition deep-links on within_or_general metrics
    expect(hierarchyHtml).toContain('110 per-condition · 10 cross-condition')
    expect(hierarchyHtml).toContain('0 per-condition · 2 cross-condition')
    expect(hierarchyHtml).toContain('Also used cross-condition (10) ↗')
    expect(hierarchyHtml).toContain('Also used cross-condition (2) ↗')
    expect(hierarchyHtml).toContain('#/atlas?intervention=all&amp;metric=mse')
    expect(hierarchyHtml).toContain('#/atlas?intervention=all&amp;evaluationScope=cross-condition&amp;metric=mse')
    expect(hierarchyHtml).toContain('#/atlas?intervention=all&amp;evaluationScope=cross-condition&amp;metric=specificity')
  })

  it('filters metrics by Per-condition and Cross-condition scope and renders both sections in Canonical table view', () => {
    const perHtml = renderToStaticMarkup(
      <OntologyExplorerView
        data={scopedMetricsFixture}
        initialSection="metrics"
        initialMetricsScope="per-condition"
      />,
    )
    expect(perHtml).toContain('<code>mse</code>')
    expect(perHtml).toContain('<strong>110</strong> protocols')
    expect(perHtml).not.toContain('<code>specificity</code>')
    expect(perHtml).not.toContain('<code>transposed-retrieval-top5-mse</code>')

    const crossHtml = renderToStaticMarkup(
      <OntologyExplorerView
        data={scopedMetricsFixture}
        initialSection="metrics"
        initialMetricsScope="cross-condition"
      />,
    )
    expect(crossHtml).toContain('<code>mse</code>')
    expect(crossHtml).toContain('<strong>10</strong> protocols')
    expect(crossHtml).toContain('<code>specificity</code>')
    expect(crossHtml).toContain('<code>transposed-retrieval-top5-mse</code>')
    expect(crossHtml).toContain('#/atlas?intervention=all&amp;evaluationScope=cross-condition&amp;metric=mse')

    const tableHtml = renderToStaticMarkup(
      <OntologyExplorerView
        data={scopedMetricsFixture}
        initialSection="metrics"
        initialMetricsView="table"
      />,
    )
    expect(tableHtml).toContain('Verbatim author wording (~245 labels)')
    expect(tableHtml).toContain('Profile, distribution &amp; set comparison metrics')
    expect(tableHtml).toContain('Cross-perturbation retrieval &amp; relational metrics')
    expect(tableHtml).toContain('<th>Matrix metric family</th>')
    expect(tableHtml).toContain('By query direction × distance')
    expect(tableHtml).toContain('Prediction-query Top-5 accuracy (MSE)')
    expect(tableHtml).toContain('Square root of mean squared coordinate error.')
    expect(tableHtml).not.toContain('Ranking-equivalence')
  })

  it('renders curated record walkthroughs with YAML, ribbon bands, and reporting pipelines', () => {
    const html = renderToStaticMarkup(
      <OntologyExplorerView data={fixture} initialSection="examples" />,
    )
    expect(html).toContain('Curated record walkthroughs')
    expect(html).toContain('Atlas matrix ribbon projection')
    expect(html).toContain('Metric resolution chain')
    expect(html).not.toContain('ranking_equivalence_family')
    expect(html).toContain('Consumed by ReportingPipeline')
    expect(html).toContain(fixture.examples[0].protocol_id)
  })
})
