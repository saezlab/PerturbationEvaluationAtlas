import { useEffect, useMemo, useState, type CSSProperties } from 'react'
import { loadOntologyReference } from './data'
import { bandValueExpandedLabel, bandValueLabel, displayToken, formatRegistryLabel } from './model'
import type {
  CanonicalMetricEntry,
  MatrixBandMapping,
  MetricScopeKind,
  OntologyEntitySpec,
  OntologyReferenceData,
  VocabularyGroup,
  VocabularyTerm,
  WideDisplayFamilyEntry,
} from './ontologyReferenceTypes'
import { bandValueTone, colorFor } from './palette'
import type { WideProtocol } from './types'
import './OntologyExplorerPage.css'

export type ExplorerTab = 'entities' | 'vocabularies' | 'matrix' | 'metrics' | 'examples'
export type MetricScopeFilter = 'all' | 'per-condition' | 'cross-condition'

const TAB_ITEMS: Array<{ id: ExplorerTab; label: string; shortLabel: string }> = [
  { id: 'entities', label: 'Entity & relationship model', shortLabel: 'Entities' },
  { id: 'vocabularies', label: 'Controlled vocabularies', shortLabel: 'Vocabularies' },
  { id: 'matrix', label: 'Atlas matrix projection', shortLabel: 'Matrix' },
  { id: 'metrics', label: 'Metric registry & families', shortLabel: 'Metrics' },
  { id: 'examples', label: 'Curated record walkthroughs', shortLabel: 'Examples' },
]

const ENTITY_LAYERS = [
  'Source & Provenance',
  'Task & Dataset Scope',
  'Protocol Construction',
  'Score Reporting',
] as const

const EXAMPLE_BAND_ORDER: Array<{ key: string; label: string; paletteKey: string }> = [
  { key: 'population', label: 'Representation', paletteKey: 'population' },
  { key: 'metric', label: 'Metric', paletteKey: 'metricGroup' },
  { key: 'space', label: 'Feature space', paletteKey: 'space' },
  { key: 'referencePopulation', label: 'Reference population', paletteKey: 'referencePopulation' },
  { key: 'featureSet', label: 'Feature set', paletteKey: 'featureSet' },
  { key: 'size', label: 'Feature number', paletteKey: 'size' },
  { key: 'targetPolicy', label: 'Target-gene policy', paletteKey: 'targetPolicy' },
  { key: 'weighting', label: 'Feature weighting', paletteKey: 'weighting' },
  { key: 'deObject', label: 'DE object', paletteKey: 'deObject' },
]

function parseTabFromSection(section?: string): ExplorerTab {
  if (
    section === 'vocabularies'
    || section === 'matrix'
    || section === 'metrics'
    || section === 'examples'
    || section === 'entities'
  ) {
    return section
  }
  return 'entities'
}

function buildAtlasFilterHref(
  filterKey: string,
  filterValue: string,
  options?: { crossPerturbationOnly?: boolean },
): string {
  const params = new URLSearchParams()
  params.set('intervention', 'all')
  if (options?.crossPerturbationOnly) {
    params.set('evaluationScope', 'cross-condition')
  }
  params.set(filterKey, filterValue)
  return `#/atlas?${params.toString()}`
}

function resolveScopeKind(item: {
  scope_kind?: MetricScopeKind
  cross_perturbation_only?: boolean
}): MetricScopeKind {
  return item.scope_kind ?? (item.cross_perturbation_only ? 'cross_perturbation' : 'within_or_general')
}

function perConditionProtocols(item: {
  per_condition_protocol_count?: number
  protocol_count: number
  cross_perturbation_only?: boolean
}): number {
  return item.per_condition_protocol_count ?? (item.cross_perturbation_only ? 0 : item.protocol_count)
}

function perConditionPapers(item: {
  per_condition_paper_count?: number
  paper_count: number
  cross_perturbation_only?: boolean
}): number {
  return item.per_condition_paper_count ?? (item.cross_perturbation_only ? 0 : item.paper_count)
}

function crossConditionProtocols(item: {
  cross_condition_protocol_count?: number
  protocol_count: number
  cross_perturbation_only?: boolean
}): number {
  return item.cross_condition_protocol_count ?? (item.cross_perturbation_only ? item.protocol_count : 0)
}

function crossConditionPapers(item: {
  cross_condition_paper_count?: number
  paper_count: number
  cross_perturbation_only?: boolean
}): number {
  return item.cross_condition_paper_count ?? (item.cross_perturbation_only ? item.paper_count : 0)
}

function orientationBadge(orientation: string): { text: string; tone: 'higher' | 'lower' | 'neutral' } {
  if (orientation === 'higher_is_better') return { text: '↑ Higher is better', tone: 'higher' }
  if (orientation === 'lower_is_better') return { text: '↓ Lower is better', tone: 'lower' }
  return { text: 'Orientation context-dependent', tone: 'neutral' }
}

function EntityModelSection({
  entities,
  selectedEntityId,
  onSelectEntity,
  onInspectVocabulary,
}: {
  entities: OntologyEntitySpec[]
  selectedEntityId: string
  onSelectEntity: (id: string) => void
  onInspectVocabulary: (vocabId: string) => void
}) {
  const entityById = useMemo(() => new Map(entities.map((e) => [e.id, e])), [entities])
  const selected = entityById.get(selectedEntityId) ?? entities[0]

  return (
    <section className="onto-section" id="entities" aria-labelledby="onto-entities-heading">
      <div className="onto-section-head">
        <div>
          <p className="page-kicker">Ontology structure</p>
          <h2 id="onto-entities-heading">Entity &amp; relationship model</h2>
        </div>
        <p className="onto-section-lead">
          Select any entity to inspect its fields, relationships, and modeling rationale—including why observed and predicted representations are tracked separately and why differential expression has a dedicated object.
        </p>
      </div>

      <div className="onto-entity-layout">
        <div className="onto-entity-diagram" role="region" aria-label="Ontology entity hierarchy">
          {ENTITY_LAYERS.map((layer) => {
            const layerEntities = entities.filter((e) => e.layer === layer)
            if (!layerEntities.length) return null
            return (
              <div className="onto-entity-layer" key={layer}>
                <p className="onto-layer-label">{layer}</p>
                <div className="onto-layer-cards">
                  {layerEntities.map((entity) => {
                    const active = entity.id === selected.id
                    const isRelated = selected.relationships.some((rel) => rel.target === entity.id)
                      || entity.relationships.some((rel) => rel.target === selected.id)
                    return (
                      <button
                        key={entity.id}
                        type="button"
                        className={`onto-entity-node${active ? ' is-selected' : ''}${!active && isRelated ? ' is-related' : ''}`}
                        aria-pressed={active}
                        onClick={() => onSelectEntity(entity.id)}
                      >
                        <span className="onto-entity-node-top">
                          <strong>{entity.name}</strong>
                          <span className="onto-count-badge">{entity.record_count.toLocaleString('en-US')}</span>
                        </span>
                        <span className="onto-entity-node-card">{entity.cardinality}</span>
                      </button>
                    )
                  })}
                </div>
              </div>
            )
          })}
        </div>

        <article className="onto-entity-inspector" aria-live="polite">
          <div className="onto-inspector-head">
            <div>
              <p className="onto-inspector-layer">{selected.layer}</p>
              <h3>{selected.name}</h3>
            </div>
            <span className="onto-inspector-count">
              <strong>{selected.record_count.toLocaleString('en-US')}</strong>
              <span>in Atlas</span>
            </span>
          </div>
          <p className="onto-inspector-cardinality">{selected.cardinality}</p>
          <p className="onto-inspector-summary">{selected.summary}</p>

          {selected.relationships.length > 0 && (
            <div className="onto-inspector-block">
              <h4>Relationships</h4>
              <div className="onto-rel-pills">
                {selected.relationships.map((rel) => {
                  const target = entityById.get(rel.target)
                  return (
                    <button
                      key={`${rel.target}-${rel.label}`}
                      type="button"
                      className="onto-rel-pill"
                      onClick={() => onSelectEntity(rel.target)}
                    >
                      <span>{rel.label}</span>
                      <strong>{target?.name ?? rel.target}</strong>
                    </button>
                  )
                })}
              </div>
            </div>
          )}

          <div className="onto-inspector-block">
            <h4>Design rationale &amp; normative rules</h4>
            <ul className="onto-rationale-list">
              {selected.rationale.map((item) => <li key={item}>{item}</li>)}
            </ul>
          </div>

          <div className="onto-inspector-block">
            <h4>Canonical fields</h4>
            <div className="onto-table-wrap">
              <table className="onto-fields-table">
                <thead>
                  <tr>
                    <th>Field</th>
                    <th>Type</th>
                    <th>Role &amp; semantics</th>
                  </tr>
                </thead>
                <tbody>
                  {selected.fields.map((field) => (
                    <tr key={field.name}>
                      <td><code>{field.name}</code></td>
                      <td className="onto-field-type">{field.type}</td>
                      <td>
                        <span>{field.description}</span>
                        {field.vocabulary_id ? (
                          <button
                            type="button"
                            className="onto-inline-jump"
                            onClick={() => onInspectVocabulary(field.vocabulary_id!)}
                          >
                            Inspect vocabulary →
                          </button>
                        ) : null}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </article>
      </div>
    </section>
  )
}

function VocabulariesSection({
  data,
  focusedVocabId,
  onClearFocusedVocab,
  onOpenMatrixProjection,
}: {
  data: OntologyReferenceData
  focusedVocabId: string | null
  onClearFocusedVocab: () => void
  onOpenMatrixProjection: () => void
}) {
  const [query, setQuery] = useState('')
  const [entityFilter, setEntityFilter] = useState<string>('all')

  const entityNames = useMemo(
    () => new Map(data.entities.map((e) => [e.id, e.name])),
    [data.entities],
  )

  const vocabEntities = useMemo(() => {
    const map = new Map<string, Set<string>>()
    for (const vocab of data.vocabularies) {
      map.set(vocab.id, new Set([vocab.entity_id]))
    }
    for (const entity of data.entities) {
      for (const field of entity.fields) {
        if (field.vocabulary_id) {
          if (!map.has(field.vocabulary_id)) map.set(field.vocabulary_id, new Set())
          map.get(field.vocabulary_id)!.add(entity.id)
        }
      }
    }
    return map
  }, [data.vocabularies, data.entities])

  const entityOptions = useMemo(() => {
    const ids = [...new Set([
      ...data.vocabularies.map((v) => v.entity_id),
      ...data.entities
        .filter((e) => e.fields.some((f) => Boolean(f.vocabulary_id)))
        .map((e) => e.id),
    ])]
    return ids.map((id) => ({ id, name: entityNames.get(id) ?? id }))
  }, [data.vocabularies, data.entities, entityNames])

  const filteredVocabularies = useMemo(() => {
    if (focusedVocabId) {
      return data.vocabularies.filter((vocab) => vocab.id === focusedVocabId)
    }
    const term = query.trim().toLowerCase()
    return data.vocabularies
      .filter((vocab) => {
        if (entityFilter !== 'all' && !vocabEntities.get(vocab.id)?.has(entityFilter)) return false
        if (!term) return true
        const vocabMatch = `${vocab.title} ${vocab.field_path} ${vocab.description}`.toLowerCase().includes(term)
        if (vocabMatch) return true
        return vocab.values.some((item) =>
          `${item.value} ${item.compact_label} ${item.expanded_label} ${item.definition}`.toLowerCase().includes(term),
        )
      })
      .map((vocab) => {
        if (!term) return vocab
        const vocabMatch = `${vocab.title} ${vocab.field_path} ${vocab.description}`.toLowerCase().includes(term)
        if (vocabMatch) return vocab
        return {
          ...vocab,
          values: vocab.values.filter((item) =>
            `${item.value} ${item.compact_label} ${item.expanded_label} ${item.definition}`.toLowerCase().includes(term),
          ),
        }
      })
  }, [data.vocabularies, entityFilter, focusedVocabId, query, vocabEntities])

  const hasActiveSearch = Boolean(query.trim())

  return (
    <section className="onto-section" id="vocabularies" aria-labelledby="onto-vocab-heading">
      <div className="onto-section-head">
        <div>
          <p className="page-kicker">Canonical schema enumerations</p>
          <h2 id="onto-vocab-heading">Controlled vocabularies</h2>
        </div>
        <p className="onto-section-lead">
          Every value below is a strictly canonical database enumeration validated by <code>database/build.py</code> and paired with live counts from the Atlas. Display bins and column-grouping rules used in the Evaluation Atlas table live separately under{' '}
          <button type="button" className="onto-inline-jump onto-inline-jump-flush" onClick={onOpenMatrixProjection}>
            Atlas matrix projection →
          </button>
          .
        </p>
      </div>

      <div className="onto-toolbar">
        <label className="onto-search">
          <span className="sr-only">Search controlled vocabularies</span>
          <input
            type="search"
            placeholder="Search canonical tokens, labels, fields, or definitions…"
            value={query}
            onChange={(event) => {
              setQuery(event.target.value)
              if (focusedVocabId) onClearFocusedVocab()
            }}
          />
        </label>
        <div className="onto-filter-pills" role="group" aria-label="Filter vocabularies by entity">
          <button
            type="button"
            className={entityFilter === 'all' && !focusedVocabId ? 'is-active' : ''}
            onClick={() => {
              setEntityFilter('all')
              onClearFocusedVocab()
            }}
          >
            All ({data.vocabularies.length})
          </button>
          {entityOptions.map((opt) => (
            <button
              key={opt.id}
              type="button"
              className={entityFilter === opt.id && !focusedVocabId ? 'is-active' : ''}
              onClick={() => {
                setEntityFilter(opt.id)
                onClearFocusedVocab()
              }}
            >
              {opt.name}
            </button>
          ))}
        </div>
      </div>

      {focusedVocabId ? (
        <div className="onto-focus-banner">
          <span>Filtered to vocabulary <code>{focusedVocabId}</code>.</span>
          <button type="button" onClick={onClearFocusedVocab}>Show all vocabularies</button>
        </div>
      ) : null}

      {filteredVocabularies.length === 0 ? (
        <p className="onto-empty">No controlled vocabularies match “{query}”.</p>
      ) : (
        <div className="onto-vocab-list">
          {filteredVocabularies.map((vocab) => (
            <VocabCard
              key={vocab.id}
              vocab={vocab}
              entityName={entityNames.get(vocab.entity_id) ?? vocab.entity_id}
              forceExpandUnused={hasActiveSearch}
            />
          ))}
        </div>
      )}
    </section>
  )
}

function VocabTermRow({
  term,
  vocab,
  hasAnyActions,
}: {
  term: VocabularyTerm
  vocab: VocabularyGroup
  hasAnyActions: boolean
}) {
  const tone = bandValueTone(term.atlas_filter_value ?? term.value)
  const accent = vocab.palette_key
    ? colorFor(vocab.palette_key, term.atlas_filter_value ?? term.value)
    : null
  const showSideSplit =
    term.item_count > 0
    && typeof term.observed_count === 'number'
    && typeof term.predicted_count === 'number'
  return (
    <tr>
      <td><code className="onto-token">{term.value}</code></td>
      <td>
        <span
          className={`onto-value-pill${accent && tone === 'normal' ? ' is-tinted' : ''}${tone === 'recessed' ? ' is-recessed' : ''}`}
          style={accent && tone === 'normal' ? ({ '--onto-pill-accent': accent } as CSSProperties) : undefined}
        >
          {term.compact_label}
        </span>
        {term.expanded_label !== term.compact_label ? (
          <span className="onto-expanded-label">{term.expanded_label}</span>
        ) : null}
      </td>
      <td>{term.definition}</td>
      <td className="onto-usage-cell">
        <strong>{term.item_count.toLocaleString('en-US')}</strong>
        <span>
          {' '}{vocab.count_unit}
          {vocab.count_unit !== 'sources' && term.paper_count > 0
            ? ` · ${term.paper_count} ${term.paper_count === 1 ? 'source' : 'sources'}`
            : ''}
        </span>
        {showSideSplit ? (
          <span className="onto-side-counts">
            {term.observed_count!.toLocaleString('en-US')} obs · {term.predicted_count!.toLocaleString('en-US')} pred
          </span>
        ) : null}
      </td>
      {hasAnyActions ? (
        <td className="onto-actions-cell">
          <span className="onto-actions-inner">
            {term.framework_page && term.framework_page !== vocab.framework_page ? (
              <a className="onto-topic-mini-link" href={`#/framework/${term.framework_page}`}>
                Guide →
              </a>
            ) : null}
          </span>
        </td>
      ) : null}
    </tr>
  )
}

function VocabCard({
  vocab,
  entityName,
  forceExpandUnused,
}: {
  vocab: VocabularyGroup
  entityName: string
  forceExpandUnused: boolean
}) {
  const hasAnyActions = vocab.values.some(
    (term) => Boolean(term.framework_page && term.framework_page !== vocab.framework_page),
  )
  const observedTerms = vocab.values.filter((term) => term.item_count > 0)
  const unusedTerms = vocab.values.filter((term) => term.item_count === 0)
  const mainTerms = observedTerms.length > 0 ? observedTerms : vocab.values
  const trailingUnused = observedTerms.length > 0 ? unusedTerms : []

  return (
    <article className="onto-vocab-card" id={`vocab-${vocab.id}`}>
      <header className="onto-vocab-card-head">
        <div>
          <div className="onto-vocab-meta">
            <span className="onto-entity-tag">{entityName}</span>
            <code>{vocab.field_path}</code>
          </div>
          <h3>{vocab.title}</h3>
          <p>{vocab.description}</p>
        </div>
        {vocab.framework_page ? (
          <a className="onto-topic-link" href={`#/framework/${vocab.framework_page}`}>
            Conceptual guide →
          </a>
        ) : null}
      </header>
      <div className="onto-table-wrap">
        <table className="onto-vocab-table">
          <thead>
            <tr>
              <th>DB token</th>
              <th>Canonical label</th>
              <th>Definition</th>
              <th>Atlas usage</th>
              {hasAnyActions ? <th>Guide</th> : null}
            </tr>
          </thead>
          <tbody>
            {mainTerms.map((term) => (
              <VocabTermRow key={term.value} term={term} vocab={vocab} hasAnyActions={hasAnyActions} />
            ))}
          </tbody>
        </table>
      </div>
      {trailingUnused.length > 0 ? (
        <details className="onto-unused-terms" open={forceExpandUnused}>
          <summary>
            <span>
              Schema-permitted {trailingUnused.length === 1 ? 'value' : 'values'} with 0 curated {vocab.count_unit} ({trailingUnused.length}):
            </span>
            <span className="onto-unused-token-list">
              {trailingUnused.map((t) => <code key={t.value} className="onto-token">{t.value}</code>)}
            </span>
          </summary>
          <div className="onto-table-wrap">
            <table className="onto-vocab-table onto-vocab-table-unused">
              <tbody>
                {trailingUnused.map((term) => (
                  <VocabTermRow key={term.value} term={term} vocab={vocab} hasAnyActions={hasAnyActions} />
                ))}
              </tbody>
            </table>
          </div>
        </details>
      ) : null}
    </article>
  )
}

function MatrixProjectionSection({
  data,
  onInspectVocabulary,
  onOpenMetrics,
}: {
  data: OntologyReferenceData
  onInspectVocabulary: (vocabId: string) => void
  onOpenMetrics: () => void
}) {
  return (
    <section className="onto-section" id="matrix" aria-labelledby="onto-matrix-heading">
      <div className="onto-section-head">
        <div>
          <p className="page-kicker">From detailed schema to readable columns</p>
          <h2 id="onto-matrix-heading">Atlas matrix projection</h2>
        </div>
        <p className="onto-section-lead">
          To keep the <a href="#/atlas">Evaluation Atlas</a> readable, each <code>AtomicProtocol</code> deterministically projects from the canonical ontology onto nine matrix header bands.
        </p>
      </div>

      <div className="onto-projection-flow" aria-label="Ontology to matrix projection overview">
        <div>
          <strong>1. Canonical ontology</strong>
          <small>Detailed AtomicProtocol &amp; DEConstruction fields</small>
        </div>
        <span className="onto-flow-arrow" aria-hidden="true">→</span>
        <div>
          <strong>2. Deterministic projection</strong>
          <small>Maps fine-grained values into display bins (e.g. exact k → 1–50)</small>
        </div>
        <span className="onto-flow-arrow" aria-hidden="true">→</span>
        <div>
          <strong>3. Evaluation Atlas matrix</strong>
          <small>Nine readable header bands with direct Atlas filters</small>
        </div>
      </div>

      <div className="onto-vocab-list">
        {data.matrix_bands.map((band, index) => (
          <MatrixBandCard
            key={band.key}
            band={band}
            bandNumber={index + 1}
            summary={data.summary}
            onInspectVocabulary={onInspectVocabulary}
            onOpenMetrics={onOpenMetrics}
          />
        ))}
      </div>
    </section>
  )
}

function MatrixBandCard({
  band,
  bandNumber,
  summary,
  onInspectVocabulary,
  onOpenMetrics,
}: {
  band: MatrixBandMapping
  bandNumber: number
  summary: OntologyReferenceData['summary']
  onInspectVocabulary: (vocabId: string) => void
  onOpenMetrics: () => void
}) {
  const isLossyOrDerived = band.projection_kind !== 'direct'
  return (
    <article className="onto-vocab-card" id={`band-${band.key}`}>
      <header className="onto-vocab-card-head">
        <div>
          <div className="onto-vocab-meta">
            <span className="onto-entity-tag">Band {bandNumber}</span>
            <span className={`onto-projection-tag${isLossyOrDerived ? ' is-transformed' : ''}`}>
              {band.projection_badge}
            </span>
            <code>{band.source_field}</code>
          </div>
          <h3>{band.label}</h3>
          <p>{band.derivation} {band.grouping_note}</p>
        </div>
        <div className="onto-band-head-actions">
          {band.vocabulary_id ? (
            <button
              type="button"
              className="onto-band-jump"
              onClick={() => onInspectVocabulary(band.vocabulary_id!)}
            >
              Canonical vocabulary →
            </button>
          ) : (
            <button
              type="button"
              className="onto-band-jump"
              onClick={onOpenMetrics}
            >
              Metric registries →
            </button>
          )}
          {band.framework_page ? (
            <a className="onto-topic-link" href={`#/framework/${band.framework_page}`}>
              Conceptual guide →
            </a>
          ) : null}
        </div>
      </header>

      {band.key === 'metric' ? (
        <div className="onto-metric-band-summary">
          <p>
            Resolves free-text author metric names (~{(summary.reported_metric_names ?? 0).toLocaleString('en-US')} source labels) across{' '}
            <strong>{summary.canonical_metrics} canonical metrics</strong> into{' '}
            <strong>{summary.wide_display_families} matrix metric families</strong> used as column headings (for example, grouping MSE, RMSE, Euclidean L2 distance, and relative L2 error under <em>MSE</em> while preserving exact formulas in the drawer).
          </p>
          <button type="button" className="onto-atlas-link" onClick={onOpenMetrics}>
            Explore all {summary.wide_display_families} matrix metric headings →
          </button>
        </div>
      ) : (
        <div className="onto-table-wrap">
          <table className="onto-vocab-table">
            <thead>
              <tr>
                <th>Matrix band label</th>
                <th>Canonical ontology rule</th>
                <th>Band meaning</th>
                <th>Atlas usage</th>
                <th>Explore</th>
              </tr>
            </thead>
            <tbody>
              {(band.values ?? []).map((item) => {
                const tone = bandValueTone(item.atlas_filter_value)
                const accent = band.palette_key
                  ? colorFor(band.palette_key, item.atlas_filter_value)
                  : null
                const canDeepLink = Boolean(band.atlas_filter_key && item.protocol_count > 0)
                return (
                  <tr key={item.value}>
                    <td>
                      <span
                        className={`onto-value-pill${accent && tone === 'normal' ? ' is-tinted' : ''}${tone === 'recessed' ? ' is-recessed' : ''}`}
                        style={accent && tone === 'normal' ? ({ '--onto-pill-accent': accent } as CSSProperties) : undefined}
                      >
                        {item.compact_label}
                      </span>
                      {item.expanded_label !== item.compact_label ? (
                        <span className="onto-expanded-label">{item.expanded_label}</span>
                      ) : null}
                    </td>
                    <td>
                      <code className="onto-token">{item.source_rule}</code>
                    </td>
                    <td>{item.definition}</td>
                    <td className="onto-usage-cell">
                      <strong>{item.protocol_count.toLocaleString('en-US')}</strong>
                      <span>
                        {' '}protocols
                        {item.paper_count > 0
                          ? ` · ${item.paper_count} ${item.paper_count === 1 ? 'source' : 'sources'}`
                          : ''}
                      </span>
                    </td>
                    <td className="onto-actions-cell">
                      {canDeepLink ? (
                        <a
                          className="onto-atlas-link"
                          href={buildAtlasFilterHref(band.atlas_filter_key!, item.atlas_filter_value)}
                        >
                          Atlas ↗
                        </a>
                      ) : null}
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      )}
    </article>
  )
}

const METRIC_SCOPE_SECTIONS: ReadonlyArray<{
  kind: MetricScopeKind
  title: string
  subtitle: string
}> = [
  {
    kind: 'within_or_general',
    title: 'Profile, distribution & set comparison metrics',
    subtitle:
      'Condition-level centroid, distributional, differential-expression, and composition formulas (which may also be pooled or correlated across conditions).',
  },
  {
    kind: 'cross_perturbation',
    title: 'Cross-perturbation retrieval & relational metrics',
    subtitle:
      'Multi-perturbation identity retrieval, neighborhood agreement, clustering, and panel-level relational formulas.',
  },
]

function MetricCanonicalTable({
  metrics,
  scopeFilter,
}: {
  metrics: CanonicalMetricEntry[]
  scopeFilter: MetricScopeFilter
}) {
  return (
    <div className="onto-table-wrap onto-metric-table-card">
      <table className="onto-vocab-table">
        <thead>
          <tr>
            <th>Canonical metric</th>
            <th>Orientation</th>
            <th>Matrix metric family</th>
            <th>Observed paper names</th>
            <th>Atlas usage</th>
            <th>Explore</th>
          </tr>
        </thead>
        <tbody>
          {metrics.map((metric) => {
            const badge = orientationBadge(metric.default_orientation)
            const primaryWide = metric.wide_display_families[0]
            const perCnt = perConditionProtocols(metric)
            const crossCnt = crossConditionProtocols(metric)
            const shownProtocols = scopeFilter === 'per-condition'
              ? perCnt
              : scopeFilter === 'cross-condition'
                ? crossCnt
                : metric.protocol_count
            const shownPapers = scopeFilter === 'per-condition'
              ? perConditionPapers(metric)
              : scopeFilter === 'cross-condition'
                ? crossConditionPapers(metric)
                : metric.paper_count
            const scopeKind = resolveScopeKind(metric)
            const showCrossBreakdown = scopeFilter === 'all'
              && scopeKind === 'within_or_general'
              && crossCnt > 0
            const deepLinkCross = scopeFilter === 'cross-condition'
              || (scopeFilter === 'all' && metric.cross_perturbation_only)
            return (
              <tr key={metric.id}>
                <td>
                  <strong>{formatRegistryLabel(metric.id, metric.label)}</strong>
                  <div><code className="onto-token">{metric.id}</code></div>
                  {metric.definition ? (
                    <p className="onto-canonical-def">{metric.definition}</p>
                  ) : null}
                </td>
                <td><span className={`onto-orient onto-orient-${badge.tone}`}>{badge.text}</span></td>
                <td>
                  <div className="onto-mapping-cell">
                    {metric.wide_display_families.length > 0 ? (
                      <div className="onto-mapping-families">
                        {metric.wide_display_families.map((id) => (
                          <span className="onto-mapping-family" key={id}>
                            <strong>{displayToken(id)}</strong>{' '}
                            <code className="onto-token">{id}</code>
                          </span>
                        ))}
                      </div>
                    ) : metric.wide_display_derivation !== 'perturbation_discrimination' ? (
                      <span className="onto-muted">—</span>
                    ) : null}
                    {metric.wide_display_derivation === 'perturbation_discrimination' ? (
                      <small className="onto-derivation-note">By query direction × distance</small>
                    ) : null}
                  </div>
                </td>
                <td>
                  {metric.reported_names.length ? (
                    <div className="onto-reported-chips">
                      {metric.reported_names.slice(0, 4).map((name) => <span key={name}>{name}</span>)}
                    </div>
                  ) : <span className="onto-muted">—</span>}
                </td>
                <td className="onto-usage-cell">
                  <strong>{shownProtocols}</strong>
                  <span> protocols · {shownPapers} {shownPapers === 1 ? 'source' : 'sources'}</span>
                  {showCrossBreakdown && primaryWide ? (
                    <div className="onto-usage-subrow">
                      <a
                        className="onto-also-cross-link onto-also-cross-inline"
                        href={buildAtlasFilterHref('metric', primaryWide, { crossPerturbationOnly: true })}
                      >
                        Also used cross-condition ({crossCnt}) ↗
                      </a>
                    </div>
                  ) : null}
                </td>
                <td className="onto-actions-cell">
                  {primaryWide && shownProtocols > 0 ? (
                    <a
                      className="onto-atlas-link"
                      href={buildAtlasFilterHref('metric', primaryWide, {
                        crossPerturbationOnly: deepLinkCross,
                      })}
                    >
                      Atlas ↗
                    </a>
                  ) : null}
                  {metric.framework_page ? (
                    <a className="onto-topic-mini-link" href={`#/framework/${metric.framework_page}`}>
                      Guide
                    </a>
                  ) : null}
                </td>
              </tr>
            )
          })}
        </tbody>
      </table>
    </div>
  )
}

function MetricRegistrySection({
  data,
  initialViewMode = 'hierarchy',
  initialScopeFilter = 'all',
}: {
  data: OntologyReferenceData
  initialViewMode?: 'hierarchy' | 'table'
  initialScopeFilter?: MetricScopeFilter
}) {
  const [viewMode, setViewMode] = useState<'hierarchy' | 'table'>(initialViewMode)
  const [scopeFilter, setScopeFilter] = useState<MetricScopeFilter>(initialScopeFilter)
  const [query, setQuery] = useState('')
  const [multiMemberOnly, setMultiMemberOnly] = useState(false)
  const [observedOnly, setObservedOnly] = useState(true)
  const [sortBy, setSortBy] = useState<'protocols' | 'papers' | 'label'>('protocols')

  const { wide_display_families, canonical_metrics } = data.metric_hierarchy
  const wideById = useMemo(
    () => new Map<string, WideDisplayFamilyEntry>(wide_display_families.map((w) => [w.id, w])),
    [wide_display_families],
  )
  const canonicalById = useMemo(
    () => new Map<string, CanonicalMetricEntry>(canonical_metrics.map((m) => [m.id, m])),
    [canonical_metrics],
  )

  const filteredWideFamilies = useMemo(() => {
    const term = query.trim().toLowerCase()
    const matches = wide_display_families.filter((wide) => {
      const perCnt = perConditionProtocols(wide)
      const crossCnt = crossConditionProtocols(wide)
      const scopeKind = resolveScopeKind(wide)
      if (scopeFilter === 'per-condition') {
        if (observedOnly ? perCnt === 0 : perCnt === 0 && scopeKind !== 'within_or_general') return false
      } else if (scopeFilter === 'cross-condition') {
        if (observedOnly ? crossCnt === 0 : crossCnt === 0 && scopeKind !== 'cross_perturbation') return false
      } else if (observedOnly && wide.protocol_count === 0) {
        return false
      }
      if (multiMemberOnly && wide.canonical_metrics.length < 2) {
        return false
      }
      if (!term) return true
      if (`${wide.id} ${wide.label} ${displayToken(wide.id)}`.toLowerCase().includes(term)) return true
      for (const metricId of wide.canonical_metrics) {
        const metric = canonicalById.get(metricId)
        if (
          metric &&
          `${metric.id} ${metric.label} ${metric.definition} ${metric.reported_names.join(' ')}`.toLowerCase().includes(term)
        ) {
          return true
        }
      }
      return false
    })
    return [...matches].sort((left, right) => {
      const leftCount = scopeFilter === 'per-condition'
        ? perConditionProtocols(left)
        : scopeFilter === 'cross-condition'
          ? crossConditionProtocols(left)
          : left.protocol_count
      const rightCount = scopeFilter === 'per-condition'
        ? perConditionProtocols(right)
        : scopeFilter === 'cross-condition'
          ? crossConditionProtocols(right)
          : right.protocol_count
      return rightCount - leftCount || left.id.localeCompare(right.id)
    })
  }, [wide_display_families, scopeFilter, observedOnly, multiMemberOnly, query, canonicalById])

  const filteredCanonical = useMemo(() => {
    const term = query.trim().toLowerCase()
    const items = canonical_metrics.filter((metric) => {
      const perCnt = perConditionProtocols(metric)
      const crossCnt = crossConditionProtocols(metric)
      const scopeKind = resolveScopeKind(metric)
      if (scopeFilter === 'per-condition') {
        if (observedOnly ? perCnt === 0 : perCnt === 0 && scopeKind !== 'within_or_general') return false
      } else if (scopeFilter === 'cross-condition') {
        if (observedOnly ? crossCnt === 0 : crossCnt === 0 && scopeKind !== 'cross_perturbation') return false
      } else if (observedOnly && metric.protocol_count === 0) {
        return false
      }
      if (multiMemberOnly) {
        const grouped = metric.wide_display_families.some(
          (wideId) => (wideById.get(wideId)?.canonical_metrics.length ?? 0) >= 2,
        )
        if (!grouped) return false
      }
      if (!term) return true
      const wideLabels = metric.wide_display_families
        .map((id) => `${id} ${displayToken(id)}`)
        .join(' ')
      return `${metric.id} ${metric.label} ${metric.definition} ${wideLabels} ${metric.reported_names.join(' ')}`
        .toLowerCase()
        .includes(term)
    })
    return [...items].sort((left, right) => {
      if (sortBy === 'label') return left.label.localeCompare(right.label)
      const leftProtocols = scopeFilter === 'per-condition'
        ? perConditionProtocols(left)
        : scopeFilter === 'cross-condition'
          ? crossConditionProtocols(left)
          : left.protocol_count
      const rightProtocols = scopeFilter === 'per-condition'
        ? perConditionProtocols(right)
        : scopeFilter === 'cross-condition'
          ? crossConditionProtocols(right)
          : right.protocol_count
      const leftPapers = scopeFilter === 'per-condition'
        ? perConditionPapers(left)
        : scopeFilter === 'cross-condition'
          ? crossConditionPapers(left)
          : left.paper_count
      const rightPapers = scopeFilter === 'per-condition'
        ? perConditionPapers(right)
        : scopeFilter === 'cross-condition'
          ? crossConditionPapers(right)
          : right.paper_count
      if (sortBy === 'papers') return rightPapers - leftPapers || rightProtocols - leftProtocols
      return rightProtocols - leftProtocols || left.label.localeCompare(right.label)
    })
  }, [canonical_metrics, scopeFilter, observedOnly, multiMemberOnly, query, sortBy, wideById])

  return (
    <section className="onto-section" id="metrics" aria-labelledby="onto-metrics-heading">
      <div className="onto-section-head">
        <div>
          <p className="page-kicker">Two-level controlled metric ontology</p>
          <h2 id="onto-metrics-heading">Metric registry &amp; matrix families</h2>
        </div>
        <p className="onto-section-lead">
          Papers often use different names for equivalent formulas—or the same name for different ones. The Atlas preserves verbatim author wording as free-text provenance (<code>metric_reported</code>, ~{(data.summary.reported_metric_names ?? 0).toLocaleString('en-US')} labels) and resolves every evaluation through two controlled ontology levels: <strong>{data.summary.canonical_metrics} canonical metrics</strong> in <code>metric_registry.yaml</code> and <strong>{data.summary.wide_display_families} matrix metric families</strong> (<code>wide_display_family</code>) used as Evaluation Atlas columns.
        </p>
      </div>

      <div className="onto-metric-flow" aria-label="Free-text provenance and two-level controlled metric hierarchy">
        <div className="onto-flow-provenance">
          <span className="onto-provenance-badge">Source provenance</span>
          <strong>metric_reported</strong>
          <small>Verbatim author wording (~{(data.summary.reported_metric_names ?? 0).toLocaleString('en-US')} labels)</small>
        </div>
        <span className="onto-flow-arrow" aria-hidden="true">→</span>
        <div className="onto-flow-controlled">
          <span>1. Standardized formula</span>
          <strong>metric_canonical ({data.summary.canonical_metrics})</strong>
          <small>Defined in metric_registry.yaml</small>
        </div>
        <span className="onto-flow-arrow" aria-hidden="true">→</span>
        <div className="onto-flow-controlled">
          <span>2. Matrix metric family</span>
          <strong>wide_display_family ({data.summary.wide_display_families})</strong>
          <small>Rank-equivalent &amp; comparable column group</small>
        </div>
      </div>

      <div className="onto-toolbar">
        <label className="onto-search">
          <span className="sr-only">Search canonical metrics, matrix metric families, or reported paper names</span>
          <input
            type="search"
            placeholder="Search canonical metric, definition, matrix family, or paper name (e.g. RMSE, PDS, MMD)…"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
          />
        </label>
        <div className="onto-scope-filter" role="group" aria-label="Metric evaluation scope">
          <span className="onto-toolbar-label">Scope</span>
          <div className="segmented-control">
            <button
              type="button"
              className={scopeFilter === 'all' ? 'is-active' : ''}
              aria-pressed={scopeFilter === 'all'}
              onClick={() => setScopeFilter('all')}
            >
              All
            </button>
            <button
              type="button"
              className={scopeFilter === 'per-condition' ? 'is-active' : ''}
              aria-pressed={scopeFilter === 'per-condition'}
              onClick={() => setScopeFilter('per-condition')}
            >
              Per-condition
            </button>
            <button
              type="button"
              className={scopeFilter === 'cross-condition' ? 'is-active' : ''}
              aria-pressed={scopeFilter === 'cross-condition'}
              onClick={() => setScopeFilter('cross-condition')}
            >
              Cross-condition
            </button>
          </div>
        </div>
        <div className="segmented-control" role="group" aria-label="Registry view mode">
          <button
            type="button"
            className={viewMode === 'hierarchy' ? 'is-active' : ''}
            aria-pressed={viewMode === 'hierarchy'}
            onClick={() => setViewMode('hierarchy')}
          >
            Hierarchy ({filteredWideFamilies.length})
          </button>
          <button
            type="button"
            className={viewMode === 'table' ? 'is-active' : ''}
            aria-pressed={viewMode === 'table'}
            onClick={() => setViewMode('table')}
          >
            Canonical table ({filteredCanonical.length})
          </button>
        </div>
        <label className="onto-checkbox-toggle">
          <input
            type="checkbox"
            checked={multiMemberOnly}
            onChange={(event) => setMultiMemberOnly(event.target.checked)}
          />
          <span>Multi-metric groups only</span>
        </label>
        <label className="onto-checkbox-toggle">
          <input
            type="checkbox"
            checked={observedOnly}
            onChange={(event) => setObservedOnly(event.target.checked)}
          />
          <span>Used in Atlas only</span>
        </label>
        {viewMode === 'table' ? (
          <label className="onto-sort-select">
            <span>Sort</span>
            <select value={sortBy} onChange={(event) => setSortBy(event.target.value as 'protocols' | 'papers' | 'label')}>
              <option value="protocols">Most protocols</option>
              <option value="papers">Most sources</option>
              <option value="label">Alphabetical</option>
            </select>
          </label>
        ) : null}
      </div>

      {viewMode === 'hierarchy' ? (
        filteredWideFamilies.length === 0 ? (
          <p className="onto-empty">No metric families match the current filter.</p>
        ) : scopeFilter === 'all' ? (
          <div className="onto-scope-sections">
            {METRIC_SCOPE_SECTIONS.map((sec) => {
              const sectionItems = filteredWideFamilies.filter((w) => resolveScopeKind(w) === sec.kind)
              if (sectionItems.length === 0) return null
              return (
                <div className="onto-metric-scope-section" key={sec.kind}>
                  <header className="onto-metric-scope-head">
                    <div className="onto-metric-scope-title-row">
                      <h3>{sec.title}</h3>
                      <span className="onto-count-badge">{sectionItems.length} {sectionItems.length === 1 ? 'family' : 'families'}</span>
                    </div>
                    <p>{sec.subtitle}</p>
                  </header>
                  <div className="onto-wide-list">
                    {sectionItems.map((wide) => (
                      <WideFamilyCard
                        key={wide.id}
                        wide={wide}
                        scopeFilter={scopeFilter}
                        canonicalById={canonicalById}
                        defaultOpen={Boolean(query.trim())}
                      />
                    ))}
                  </div>
                </div>
              )
            })}
          </div>
        ) : (
          <div className="onto-wide-list">
            {filteredWideFamilies.map((wide) => (
              <WideFamilyCard
                key={wide.id}
                wide={wide}
                scopeFilter={scopeFilter}
                canonicalById={canonicalById}
                defaultOpen={Boolean(query.trim())}
              />
            ))}
          </div>
        )
      ) : filteredCanonical.length === 0 ? (
        <p className="onto-empty">No canonical metrics match the current filter.</p>
      ) : scopeFilter === 'all' ? (
        <div className="onto-scope-sections">
          {METRIC_SCOPE_SECTIONS.map((sec) => {
            const sectionItems = filteredCanonical.filter((m) => resolveScopeKind(m) === sec.kind)
            if (sectionItems.length === 0) return null
            return (
              <div className="onto-metric-scope-section" key={sec.kind}>
                <header className="onto-metric-scope-head">
                  <div className="onto-metric-scope-title-row">
                    <h3>{sec.title}</h3>
                    <span className="onto-count-badge">{sectionItems.length} {sectionItems.length === 1 ? 'metric' : 'metrics'}</span>
                  </div>
                  <p>{sec.subtitle}</p>
                </header>
                <MetricCanonicalTable metrics={sectionItems} scopeFilter={scopeFilter} />
              </div>
            )
          })}
        </div>
      ) : (
        <MetricCanonicalTable metrics={filteredCanonical} scopeFilter={scopeFilter} />
      )}
    </section>
  )
}

function WideFamilyCard({
  wide,
  scopeFilter,
  canonicalById,
  defaultOpen,
}: {
  wide: WideDisplayFamilyEntry
  scopeFilter: MetricScopeFilter
  canonicalById: Map<string, CanonicalMetricEntry>
  defaultOpen: boolean
}) {
  const displayName = displayToken(wide.id)
  const scopeKind = resolveScopeKind(wide)
  const perCnt = perConditionProtocols(wide)
  const crossCnt = crossConditionProtocols(wide)
  const shownProtocols = scopeFilter === 'per-condition'
    ? perCnt
    : scopeFilter === 'cross-condition'
      ? crossCnt
      : wide.protocol_count
  const shownPapers = scopeFilter === 'per-condition'
    ? perConditionPapers(wide)
    : scopeFilter === 'cross-condition'
      ? crossConditionPapers(wide)
      : wide.paper_count
  const showWithinCrossBreakdown = scopeFilter === 'all'
    && scopeKind === 'within_or_general'
    && crossCnt > 0
  const deepLinkCross = scopeFilter === 'cross-condition'
    || (scopeFilter === 'all' && wide.cross_perturbation_only)

  return (
    <details className="onto-wide-card" open={defaultOpen}>
      <summary>
        <div className="onto-wide-summary-left">
          <strong>{displayName}</strong>
          <code>{wide.id}</code>
          {wide.canonical_metrics.length > 1 ? (
            <span className="onto-group-chip">{wide.canonical_metrics.length} canonical metrics</span>
          ) : null}
          {showWithinCrossBreakdown ? (
            <span className="onto-cross-breakdown-pill">
              {perCnt} per-condition · {crossCnt} cross-condition
            </span>
          ) : null}
        </div>
        <div className="onto-wide-summary-right">
          <span><strong>{shownProtocols}</strong> protocols · <strong>{shownPapers}</strong> {shownPapers === 1 ? 'source' : 'sources'}</span>
        </div>
      </summary>
      <div className="onto-wide-body">
        <div className="onto-wide-actions">
          {shownProtocols > 0 ? (
            <a
              className="onto-atlas-link"
              href={buildAtlasFilterHref('metric', wide.id, {
                crossPerturbationOnly: deepLinkCross,
              })}
            >
              Open “{displayName}” in Atlas ↗
            </a>
          ) : null}
          {showWithinCrossBreakdown ? (
            <a
              className="onto-also-cross-link"
              href={buildAtlasFilterHref('metric', wide.id, { crossPerturbationOnly: true })}
            >
              Also used cross-condition ({crossCnt}) ↗
            </a>
          ) : null}
          {wide.framework_page ? (
            <a className="onto-topic-link" href={`#/framework/${wide.framework_page}`}>
              Read conceptual page →
            </a>
          ) : null}
        </div>
        <div className="onto-canonical-grid">
          {wide.canonical_metrics.map((metricId) => {
            const metric = canonicalById.get(metricId)
            if (!metric) return null
            const badge = orientationBadge(metric.default_orientation)
            const metricProtocols = scopeFilter === 'per-condition'
              ? perConditionProtocols(metric)
              : scopeFilter === 'cross-condition'
                ? crossConditionProtocols(metric)
                : metric.protocol_count
            const metricPapers = scopeFilter === 'per-condition'
              ? perConditionPapers(metric)
              : scopeFilter === 'cross-condition'
                ? crossConditionPapers(metric)
                : metric.paper_count
            return (
              <div className="onto-canonical-card" key={metric.id}>
                <div className="onto-canonical-top">
                  <strong>{formatRegistryLabel(metric.id, metric.label)}</strong>
                  <span className={`onto-orient onto-orient-${badge.tone}`}>{badge.text}</span>
                </div>
                <code className="onto-token">{metric.id}</code>
                {metric.definition ? (
                  <p className="onto-canonical-def">{metric.definition}</p>
                ) : null}
                <div className="onto-canonical-meta">
                  <span>{metricProtocols} protocols · {metricPapers} {metricPapers === 1 ? 'source' : 'sources'}</span>
                  {metric.wide_display_derivation === 'perturbation_discrimination' ? (
                    <span className="onto-derivation-note">By query direction × distance</span>
                  ) : null}
                </div>
                {metric.reported_names.length > 0 ? (
                  <div className="onto-reported-chips">
                    <span className="onto-reported-label">Reported as:</span>
                    {metric.reported_names.slice(0, 5).map((name) => <span key={name}>{name}</span>)}
                  </div>
                ) : null}
              </div>
            )
          })}
        </div>
      </div>
    </details>
  )
}

function ExamplesSection({ data }: { data: OntologyReferenceData }) {
  const [selectedId, setSelectedId] = useState(data.examples[0]?.id ?? '')
  const example = data.examples.find((item) => item.id === selectedId) ?? data.examples[0]
  if (!example) return null

  return (
    <section className="onto-section" id="examples" aria-labelledby="onto-examples-heading">
      <div className="onto-section-head">
        <div>
          <p className="page-kicker">From YAML record to Atlas matrix</p>
          <h2 id="onto-examples-heading">Curated record walkthroughs</h2>
        </div>
        <p className="onto-section-lead">
          Inspect real curated protocols side by side with their Atlas matrix ribbon projection, metric resolution chain, and linked reporting pipelines.
        </p>
      </div>

      <div className="onto-example-tabs" role="tablist" aria-label="Example curated protocols">
        {data.examples.map((item) => {
          const active = item.id === example.id
          return (
            <button
              key={item.id}
              type="button"
              role="tab"
              aria-selected={active}
              className={active ? 'is-active' : ''}
              onClick={() => setSelectedId(item.id)}
            >
              <strong>{item.title}</strong>
              <span>{item.subtitle}</span>
            </button>
          )
        })}
      </div>

      <div className="onto-example-card">
        <div className="onto-example-intro">
          <div>
            <h3>{example.title}</h3>
            <p className="onto-example-source">
              Source: <a href={`#/papers/${encodeURIComponent(example.paper)}`}>{example.paper_title}</a>
              {example.paper_year ? ` (${example.paper_year})` : ''} · <code>{example.protocol_id}</code>
            </p>
            <p>{example.why_notable}</p>
          </div>
          <div className="onto-example-actions">
            <a className="onto-atlas-link prominent" href={example.atlas_link}>
              Open matching columns in Atlas ↗
            </a>
            <a className="onto-topic-link" href={`#/papers/${encodeURIComponent(example.paper)}`}>
              Inspect source record →
            </a>
          </div>
        </div>

        <div className="onto-example-grid">
          <div className="onto-example-yaml">
            <h4>Canonical YAML (<code>database/records/{example.paper}.yaml</code>)</h4>
            <pre><code>{example.yaml_snippet}</code></pre>
          </div>

          <div className="onto-example-projection">
            <h4>Atlas matrix ribbon projection</h4>
            <div className="onto-ribbon-table">
              {EXAMPLE_BAND_ORDER.map((band) => {
                const rawVal = example.matrix_bands[band.key] ?? 'N/A'
                const tone = bandValueTone(rawVal)
                const accent = band.key === 'metric'
                  ? colorFor('metricGroup', example.matrix_bands.metricFamily ?? 'Expression centroid')
                  : colorFor(band.paletteKey, rawVal)
                const bandKey = band.key as keyof WideProtocol
                const compact = band.key === 'metric'
                  ? displayToken(rawVal)
                  : bandValueLabel(bandKey, rawVal)
                const expanded = band.key === 'metric'
                  ? displayToken(rawVal)
                  : bandValueExpandedLabel(bandKey, rawVal)
                return (
                  <div className="onto-ribbon-row" key={band.key}>
                    <span className="onto-ribbon-label">{band.label}</span>
                    <span
                      className={`onto-value-pill${tone === 'normal' ? ' is-tinted' : ' is-recessed'}`}
                      style={tone === 'normal' ? ({ '--onto-pill-accent': accent } as CSSProperties) : undefined}
                      title={expanded}
                    >
                      {compact}
                    </span>
                    <span className="onto-ribbon-expanded">{expanded !== compact ? expanded : ''}</span>
                  </div>
                )
              })}
              <div className="onto-ribbon-row">
                <span className="onto-ribbon-label">Comparison scope</span>
                <span className="onto-value-pill">{example.matrix_bands.crossPerturbation}</span>
                <span className="onto-ribbon-expanded" />
              </div>
            </div>

            <div className="onto-resolution-box">
              <h4>Metric resolution chain</h4>
              <ol>
                <li><span>metric_reported</span><strong>{example.metric_reported}</strong></li>
                <li><span>metric_canonical</span><code>{example.metric_canonical}</code></li>
                <li><span>wide_display_family</span><code>{example.wide_display_family}</code></li>
              </ol>
            </div>

            {example.reporting_pipelines.length > 0 ? (
              <div className="onto-resolution-box">
                <h4>Consumed by ReportingPipeline ({example.reporting_pipelines.length})</h4>
                <ul className="onto-pipeline-list">
                  {example.reporting_pipelines.map((pipe) => (
                    <li key={pipe.id}>
                      <strong>{pipe.label}</strong>
                      <code>{pipe.step_summary}</code>
                    </li>
                  ))}
                </ul>
              </div>
            ) : null}
          </div>
        </div>
      </div>
    </section>
  )
}

export function OntologyExplorerView({
  data,
  initialSection,
  initialMetricsView,
  initialMetricsScope,
}: {
  data: OntologyReferenceData
  initialSection?: string
  initialMetricsView?: 'hierarchy' | 'table'
  initialMetricsScope?: MetricScopeFilter
}) {
  const [tabOverride, setTabOverride] = useState<{ section: string | undefined; tab: ExplorerTab } | null>(null)
  const [selectedEntityId, setSelectedEntityId] = useState<string>(data.entities[0]?.id ?? 'scholarly_record')
  const [focusedVocabId, setFocusedVocabId] = useState<string | null>(null)

  const activeTab = tabOverride && tabOverride.section === initialSection
    ? tabOverride.tab
    : parseTabFromSection(initialSection)

  function setActiveTab(tab: ExplorerTab) {
    setTabOverride({ section: initialSection, tab })
  }

  function handleInspectVocabulary(vocabId: string) {
    setFocusedVocabId(vocabId)
    setActiveTab('vocabularies')
    if (typeof window !== 'undefined') {
      window.requestAnimationFrame(() => {
        const target = document.getElementById(`vocab-${vocabId}`) ?? document.getElementById('vocabularies')
        target?.scrollIntoView({ behavior: 'smooth', block: 'start' })
      })
    }
  }

  return (
    <div className="ontology-explorer-page page-width">
      <nav className="breadcrumbs" aria-label="Breadcrumb">
        <a href="#/framework">Evaluation Framework</a>
        <span>/</span>
        <span>Technical Ontology</span>
      </nav>

      <header className="onto-hero">
        <div className="onto-hero-copy">
          <div className="onto-hero-kicker-row">
            <p className="page-kicker">Technical specification</p>
            <span className="onto-schema-badge">Schema v{data.schema_version}.0</span>
          </div>
          <h1>Evaluation-protocol ontology</h1>
          <p>
            While the <a href="#/framework">Evaluation Framework</a> introduces the conceptual taxonomy, this explorer documents the formal data model behind the Atlas and how it maps onto simplified matrix columns.
          </p>
        </div>
      </header>

      <nav className="onto-tabs" aria-label="Ontology sections" role="tablist">
        {TAB_ITEMS.map((tab) => {
          const active = activeTab === tab.id
          return (
            <button
              key={tab.id}
              type="button"
              role="tab"
              aria-selected={active}
              className={active ? 'is-active' : ''}
              onClick={() => setActiveTab(tab.id)}
            >
              <span className="onto-tab-full">{tab.label}</span>
              <span className="onto-tab-short">{tab.shortLabel}</span>
            </button>
          )
        })}
      </nav>

      {activeTab === 'entities' ? (
        <EntityModelSection
          entities={data.entities}
          selectedEntityId={selectedEntityId}
          onSelectEntity={setSelectedEntityId}
          onInspectVocabulary={handleInspectVocabulary}
        />
      ) : null}

      {activeTab === 'vocabularies' ? (
        <VocabulariesSection
          data={data}
          focusedVocabId={focusedVocabId}
          onClearFocusedVocab={() => setFocusedVocabId(null)}
          onOpenMatrixProjection={() => setActiveTab('matrix')}
        />
      ) : null}

      {activeTab === 'matrix' ? (
        <MatrixProjectionSection
          data={data}
          onInspectVocabulary={handleInspectVocabulary}
          onOpenMetrics={() => setActiveTab('metrics')}
        />
      ) : null}

      {activeTab === 'metrics' ? (
        <MetricRegistrySection
          data={data}
          initialViewMode={initialMetricsView}
          initialScopeFilter={initialMetricsScope}
        />
      ) : null}

      {activeTab === 'examples' ? <ExamplesSection data={data} /> : null}
    </div>
  )
}

export function OntologyExplorerPage({ initialSection }: { initialSection?: string }) {
  const [data, setData] = useState<OntologyReferenceData | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let active = true
    loadOntologyReference()
      .then((result) => {
        if (active) setData(result)
      })
      .catch((err: unknown) => {
        if (active) setError(err instanceof Error ? err.message : 'Failed to load ontology reference.')
      })
    return () => {
      active = false
    }
  }, [])

  if (error) {
    return (
      <div className="state-message">
        <h1>Could not load the ontology explorer</h1>
        <p>{error}</p>
        <p className="state-message-actions"><a href="#/framework">Return to Evaluation Framework</a></p>
      </div>
    )
  }
  if (!data) {
    return <div className="state-message"><p>Loading technical ontology…</p></div>
  }
  return <OntologyExplorerView data={data} initialSection={initialSection} />
}
