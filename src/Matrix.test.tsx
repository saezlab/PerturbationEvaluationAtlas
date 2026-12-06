import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import { Matrix } from './Matrix'
import { bandValueTone } from './palette'
import type { Paper, WideProtocol } from './types'

const samplePaper: Paper = {
  paper: 'paper-1',
  work_id: 'work-1',
  title: 'Example Paper',
  year: 2026,
  authors: 'Doe et al.',
  publication_role: 'benchmark_paper',
  record_type: 'paper',
  venue: 'BioRxiv',
  doi: '',
  url: '',
  coverage: '',
  protocol_count: 2,
  context_count: 2,
  evidence_count: 1,
  datasets: ['k562'],
  notes: '',
}

const sampleProtocols: WideProtocol[] = [
  {
    id: 'p1',
    population: 'pseudobulk',
    space: 'gene_expression',
    referencePopulation: 'Control',
    featureSet: 'deg',
    size: '1-50',
    targetPolicy: 'exclude_own_target',
    weighting: 'weighted',
    deObject: 'N/A',
    metric: 'pearson',
    metricFamily: 'Expression centroid',
    crossPerturbation: 'Per condition',
    prevalence: 1,
  },
  {
    id: 'p2',
    population: 'pseudobulk',
    space: 'gene_expression',
    referencePopulation: 'Control',
    featureSet: 'all',
    size: 'N/A',
    targetPolicy: 'unspecified',
    weighting: 'unweighted',
    deObject: 'N/A',
    metric: 'mae',
    metricFamily: 'Expression centroid',
    crossPerturbation: 'Per condition',
    prevalence: 1,
  },
  {
    id: 'p3',
    population: 'gene_other_stat',
    space: 'biological_program',
    referencePopulation: 'Control',
    featureSet: 'curated',
    size: 'N/A',
    targetPolicy: 'not_applicable',
    weighting: 'unweighted',
    deObject: 'N/A',
    metric: 'mse',
    metricFamily: 'Expression centroid',
    crossPerturbation: 'Per condition',
    prevalence: 1,
  },
]

describe('Matrix header band styling', () => {
  it('classifies N/A, not_applicable, all, unweighted, and unspecified values distinctly', () => {
    expect(bandValueTone('N/A')).toBe('recessed')
    expect(bandValueTone('not_applicable')).toBe('recessed')
    expect(bandValueTone('all')).toBe('recessed')
    expect(bandValueTone('unweighted')).toBe('recessed')
    expect(bandValueTone('unspecified')).toBe('unspecified')
    expect(bandValueTone('Pending evidence review')).toBe('unspecified')
    expect(bandValueTone('ordinary')).toBe('normal')
    expect(bandValueTone('deg')).toBe('normal')
    expect(bandValueTone('weighted')).toBe('normal')
  })

  it('renders soft transparent color bands while recessing N/A and muting Unspecified', () => {
    const html = renderToStaticMarkup(<Matrix
      papers={[samplePaper]}
      protocols={sampleProtocols}
      cells={new Map()}
      visibleCountByPaper={new Map([['paper-1', 0]])}
      onHover={() => {}}
      onSelect={() => {}}
    />)

    expect(html).toContain('band-cell--colored')
    expect(html).toContain('--band-accent:')
    expect(html).toContain('band-cell--recessed')
    expect(html).toContain('band-cell--unspecified')
    expect(html).toContain('aria-label="Representation: Other gene statistic (STAT)"')
  })

  it('exposes accessible titles and aria-labels on single-column Metric header cells', () => {
    const html = renderToStaticMarkup(<Matrix
      papers={[samplePaper]}
      protocols={sampleProtocols}
      cells={new Map()}
      visibleCountByPaper={new Map([['paper-1', 0]])}
      onHover={() => {}}
      onSelect={() => {}}
    />)

    expect(html).not.toContain('metric-leaf-row')
    expect(html).toContain('aria-label="Metric: Pearson"')
    expect(html).toContain('title="Pearson"')
    expect(html).toContain('aria-label="Metric: MAE"')
    expect(html).toContain('aria-label="Metric: MSE"')
  })

  it('renders paper labels in a dedicated left pane outside the scrollable matrix table', () => {
    const html = renderToStaticMarkup(<Matrix
      papers={[samplePaper]}
      protocols={sampleProtocols}
      cells={new Map()}
      visibleCountByPaper={new Map([['paper-1', 0]])}
      onHover={() => {}}
      onSelect={() => {}}
    />)

    expect(html).toContain('class="matrix-body-pane"')
    expect(html).toContain('class="matrix-papers-scroll"')
    expect(html).toContain('class="paper-cell role-start"')
    expect(html).not.toContain('<th class="paper-cell"')
    const tableMarkup = html.slice(html.indexOf('<table'))
    expect(tableMarkup).not.toContain('paper-cell')
    expect((tableMarkup.match(/<col /g) ?? []).length).toBe(sampleProtocols.length)
  })
})
