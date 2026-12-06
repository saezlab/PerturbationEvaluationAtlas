import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import { ontologyNodes } from './contentData'
import { FrameworkDirectory, FrameworkPage } from './FrameworkPage'
import { TaxonomyDiagram } from './TaxonomyDiagram'

describe('FrameworkDirectory', () => {
  it('uses Figure 1 Representation titles without dangling sub-topic chips', () => {
    const html = renderToStaticMarkup(<FrameworkDirectory />)
    expect(html).not.toContain('Accessible hierarchy')
    expect(html).toContain('Topic guides')
    expect(html).toContain('Explore framework topics')
    expect(html).toContain('Embedding &amp; enrichment')
    expect(html).not.toContain('Topics under Embedding')
    expect(html).not.toContain('Topics under Population summarization')
    expect(html).not.toContain('Search topics or metrics')
  })

  it('keeps Enrichment analysis and Cell annotation behind their parent pages', () => {
    const embeddingHtml = renderToStaticMarkup(<FrameworkPage slug="embedding" />)
    expect(embeddingHtml).toContain('#/framework/enrichment-analysis')
    const popHtml = renderToStaticMarkup(<FrameworkPage slug="population-summarization" />)
    expect(popHtml).toContain('#/framework/cell-annotation')
  })

  it('nests individual metrics inside all five metric family cards', () => {
    const html = renderToStaticMarkup(<FrameworkDirectory />)
    expect(html).toContain('Topics under Centroid metrics')
    expect(html).toContain('Topics under Marginal distribution metrics')
    expect(html).toContain('Topics under Joint distribution metrics')
    expect(html).toContain('Topics under Composition metrics')
    expect(html).toContain('Topics under Differential-expression metrics')
    expect(html).toContain('Poisson NLL')
    expect(html).toContain('Negative-binomial NLL')
    expect(html).toContain('Aitchison distance')
    expect(html).toContain('Jaccard similarity')
    expect(html).toContain('AUPRC')
    expect(html).toContain('#/framework/retrieval-based-evaluation#perturbation-discrimination-score-pds')
    expect(html).toContain('#/framework/effect-size-evaluation#magnitude-summaries')
    expect(html).toContain('#/framework/baseline-normalization#negative-reference')
    expect(html).toContain('#/framework/baseline-normalization#positive-reference')
    expect(html).toContain('#/framework/aggregation-reporting#stratified-reporting')

    const centroidIdx = html.indexOf('Topics under Centroid metrics')
    const pearsonIdx = html.indexOf('Pearson correlation')
    const jointIdx = html.indexOf('Topics under Joint distribution metrics')
    const wassersteinIdx = html.indexOf('Wasserstein distance')

    expect(centroidIdx).toBeGreaterThan(-1)
    expect(pearsonIdx).toBeGreaterThan(centroidIdx)
    expect(jointIdx).toBeGreaterThan(pearsonIdx)
    expect(wassersteinIdx).toBeGreaterThan(jointIdx)
  })
})

describe('TaxonomyDiagram views', () => {
  it('renders the Figure 1-aligned Overview view by default with view toggle buttons', () => {
    const html = renderToStaticMarkup(<FrameworkPage />)
    expect(html).toContain('aria-label="Taxonomy diagram view"')
    expect(html).toContain('aria-pressed="true">Overview</button>')
    expect(html).toContain('aria-pressed="false">Composable</button>')
    expect(html).toContain('Evaluation protocol overview pipeline')
    expect(html).toContain('Preprocessing')
    expect(html).toContain('Pseudobulk')
    expect(html).toContain('Reference centering')
    expect(html).toContain('Expression aggregation')
    expect(html).toContain('Delta vector')
    expect(html).toContain('Single-cell distribution')
    expect(html).toContain('Composition summarization')
    expect(html).toContain('Composition vector')
    expect(html).toContain('Differential-expression analysis')
    expect(html).toContain('Differential-expression outputs')
    expect(html).toContain('Retrieval-based evaluation')
    expect(html).toContain('Effect-size evaluation')
    expect(html).toContain('Baseline normalization')
    expect(html).toContain('Aggregation &amp; stratification')
    expect(html).toContain('JSD · Aitchison · Total variation')
    expect(html).not.toContain('Filter topics by framework stage')
    expect(html).toContain('Centroid metrics')
    expect(html).toContain('Marginal distribution metrics')
    expect(html).toContain('Joint distribution metrics')
    expect(html).toContain('Composition metrics')
    expect(html).toContain('Differential-expression metrics')
    expect(html).toContain('the metric registry &amp; matrix families')
    expect(html).not.toContain('ranking-equivalence')
    expect(html).not.toContain('Composable protocol grammar')
  })

  it('preserves the Composable grammar view when requested', () => {
    const html = renderToStaticMarkup(<TaxonomyDiagram view="composable" />)
    expect(html).toContain('Composable protocol grammar')
    expect(html).toContain('Atomic operations')
    expect(html).toContain('Input representation')
    expect(html).toContain('Embedding &amp; enrichment')
    expect(html).toContain('Population summarization')
    expect(html).toContain('Perturbation-effect isolation')
    expect(html).not.toContain('Evaluation protocol overview pipeline')
  })

  it('emits only valid framework page links across both diagram views', () => {
    const validPages = new Set(ontologyNodes.map((node) => node.page))
    for (const view of ['overview', 'composable'] as const) {
      const html = renderToStaticMarkup(<TaxonomyDiagram view={view} />)
      const hrefs = Array.from(html.matchAll(/href="#\/framework\/([^"#]+)(?:#[^"]*)?"/g), (match) => match[1])
      expect(hrefs.length).toBeGreaterThan(10)
      for (const page of hrefs) {
        expect(validPages.has(page), `Invalid link target in ${view} view: ${page}`).toBe(true)
      }
    }
  })
})
