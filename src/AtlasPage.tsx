import { useCallback, useEffect, useMemo, useRef, useState, type CSSProperties, type SyntheticEvent } from 'react'
import { AtlasScopeFilters } from './AtlasScopeFilters'
import { CellDetails, HoverCard, PaperDetails } from './Details'
import { Matrix } from './Matrix'
import { bandValueTone, colorFor } from './palette'
import {
  availableInterventionKeys, bandOrderForGrouping, bandValueExpandedLabel, buildCells,
  compareBandValues, contextHasIntervention, DEFAULT_COLUMN_GROUPING, DEFAULT_REPORTING_TIER,
  eligibleDatasetsForInterventions, formatToken, METRIC_FAMILY_ORDER, ROLE_LABELS, sortPapers,
  sortWideProtocols, splitIds, TARGET_CONTEXT_ORDER, tierMatches, VISIBLE_ROLE_ORDER,
  visiblePublicationRole, wideProtocol, type ColumnGrouping, type VisiblePublicationRole,
} from './model'
import type {
  ReportingPipeline, ReportingTier, WideProtocol,
} from './types'
import type { Hover, Selection } from './ui-types'
import { useAtlasData, useAtlasEvidence, useAtlasReportingPipelines } from './useAtlasData'

const DEFAULT_INTERVENTION = 'genetic:1'
const DEFAULT_YEAR_TO = new Date().getFullYear()

export type ProtocolFilterKey =
  | 'metricFamily' | 'metric' | 'population' | 'referencePopulation'
  | 'featureSet' | 'size' | 'targetPolicy' | 'space' | 'weighting' | 'deObject'
  | 'crossPerturbation'
export type ProtocolFilters = Record<ProtocolFilterKey, Set<string>>
export type EvaluationScope = 'per-condition' | 'cross-condition'

function emptyFilters(): ProtocolFilters {
  return {
    metricFamily: new Set(), metric: new Set(), population: new Set(),
    referencePopulation: new Set(), featureSet: new Set(), size: new Set(),
    targetPolicy: new Set(), space: new Set(), weighting: new Set(), deObject: new Set(),
    crossPerturbation: new Set(),
  }
}

const PROTOCOL_FILTER_KEYS: readonly ProtocolFilterKey[] = [
  'metricFamily', 'metric', 'population', 'referencePopulation',
  'featureSet', 'size', 'targetPolicy', 'space', 'weighting', 'deObject',
  'crossPerturbation',
]

function parseAtlasQuery(query = ''): {
  allInterventions: boolean
  interventions: string[]
  evaluationScope: EvaluationScope
  protocolFilters: ProtocolFilters
} {
  const params = new URLSearchParams(query)
  const rawInterventions = params.getAll('intervention').flatMap((v) => v.split(',')).filter(Boolean)
  const allInterventions = rawInterventions.includes('all')
  const interventions = allInterventions ? [] : rawInterventions
  const protocolFilters = emptyFilters()
  for (const key of PROTOCOL_FILTER_KEYS) {
    const values = params.getAll(key).filter(Boolean)
    if (values.length) protocolFilters[key] = new Set(values)
  }
  const rawScope = params.get('evaluationScope')
  const evaluationScope: EvaluationScope =
    rawScope === 'cross-condition' || (rawScope === null && protocolFilters.crossPerturbation.size > 0)
      ? 'cross-condition'
      : 'per-condition'
  return { allInterventions, interventions, evaluationScope, protocolFilters }
}

const FILTER_LABELS: Record<ProtocolFilterKey, string> = {
  metricFamily: 'Metric family', metric: 'Metric', population: 'Representation',
  referencePopulation: 'Reference population', featureSet: 'Feature set',
  size: 'Feature number', targetPolicy: 'Target-gene policy', space: 'Feature space', weighting: 'Feature weighting',
  deObject: 'DE object', crossPerturbation: 'Cross-condition mode',
}
const PRIMARY_PROTOCOL_FILTERS: ProtocolFilterKey[] = ['population', 'metric', 'crossPerturbation']
const SECONDARY_PROTOCOL_FILTERS: ProtocolFilterKey[] = [
  'space', 'referencePopulation', 'featureSet', 'size', 'targetPolicy', 'weighting', 'deObject', 'metricFamily',
]

const GUIDE_PROTOCOL_ROWS = [
  { key: 'population', label: 'Representation', first: 'PBULK', second: 'PBULK', colorKey: 'population', colorValue: 'pseudobulk' },
  { key: 'space', label: 'Feature space', first: 'GEX', second: 'GEX', colorKey: 'space', colorValue: 'gene_expression' },
  { key: 'referencePopulation', label: 'Reference population', first: 'Control', second: 'Control', colorKey: 'referencePopulation', colorValue: 'Control' },
  { key: 'featureSet', label: 'Feature set', first: 'DEG', second: 'DEG', colorKey: 'featureSet', colorValue: 'deg', focal: true },
  { key: 'size', label: 'Feature number', first: '51–250', second: '51–250', colorKey: 'size', colorValue: '51-250' },
  { key: 'targetPolicy', label: 'Target-gene policy', first: 'Ordinary', second: 'Own target excluded', colorKey: 'targetPolicy', colorValue: 'ordinary', secondColorValue: 'exclude_own_target', focal: true, changed: true },
  { key: 'weighting', label: 'Feature weighting', first: 'Unweighted', second: 'Unweighted', colorKey: 'weighting', colorValue: 'unweighted' },
  { key: 'deObject', label: 'DE object', first: 'N/A', second: 'N/A', colorKey: 'deObject', colorValue: 'N/A' },
  { key: 'metric', label: 'Metric', first: 'Pearson', second: 'Cosine', colorKey: 'metricGroup', colorValue: 'Expression centroid', changed: true },
]

function serializeAtlasQuery({
  selectedInterventions,
  interventionOptions,
  evaluationScope,
  protocolFilters,
}: {
  selectedInterventions: Set<string>
  interventionOptions: string[]
  evaluationScope: EvaluationScope
  protocolFilters: ProtocolFilters
}): string {
  const params = new URLSearchParams()
  const isAllInterventions = interventionOptions.length > 0
    && selectedInterventions.size === interventionOptions.length
  const isDefaultIntervention = selectedInterventions.size === 1
    && selectedInterventions.has(DEFAULT_INTERVENTION)
  if (isAllInterventions) {
    params.set('intervention', 'all')
  } else if (!isDefaultIntervention && selectedInterventions.size > 0) {
    for (const value of [...selectedInterventions].sort()) {
      params.append('intervention', value)
    }
  }
  if (evaluationScope !== 'per-condition') {
    params.set('evaluationScope', evaluationScope)
  }
  for (const key of PROTOCOL_FILTER_KEYS) {
    for (const value of [...protocolFilters[key]].sort()) {
      params.append(key, value)
    }
  }
  return params.toString()
}

function keepPopoverInViewport(details: HTMLDetailsElement) {
  const popover = details.querySelector<HTMLElement>(':scope > .filter-popover, :scope > .more-filter-popover, :scope > .atlas-view-options-popover')
  if (!popover) return
  popover.style.left = ''
  popover.style.right = ''
  if (!details.open) return
  if (window.getComputedStyle(popover).position !== 'absolute') return
  const rect = popover.getBoundingClientRect()
  if (rect.right > window.innerWidth - 12) {
    popover.style.left = 'auto'
    popover.style.right = '0'
    const flipped = popover.getBoundingClientRect()
    if (flipped.left < 12) {
      popover.style.right = `${Math.round(flipped.left - 12)}px`
    }
  }
}

function closeSiblingDetails(event: SyntheticEvent<HTMLDetailsElement>) {
  const target = event.currentTarget
  keepPopoverInViewport(target)
  if (!target.open) return
  const parent = target.parentElement
  if (!parent) return
  for (const sibling of parent.children) {
    if (sibling instanceof HTMLDetailsElement && sibling !== target && sibling.open) {
      sibling.open = false
    }
  }
}

function MultiFilter({
  filterKey, values, selected, onChange,
}: {
  filterKey: ProtocolFilterKey
  values: string[]
  selected: Set<string>
  onChange: (key: ProtocolFilterKey, value: string) => void
}) {
  if (values.length < 2) return null
  return (
    <details className="filter-menu" onToggle={closeSiblingDetails}>
      <summary>{FILTER_LABELS[filterKey]}{selected.size ? <span>{selected.size}</span> : null}</summary>
      <div className="filter-popover">
        {values.map((value) => {
          const displayLabel = bandValueExpandedLabel(filterKey, value)
          return (
            <label key={value}>
              <input
                type="checkbox"
                aria-label={`${FILTER_LABELS[filterKey]}: ${displayLabel}`}
                checked={selected.has(value)}
                onChange={() => onChange(filterKey, value)}
              />
              {displayLabel}
            </label>
          )
        })}
      </div>
    </details>
  )
}

export function AtlasPage({ query = '' }: { query?: string }) {
  const initialQuery = useMemo(() => parseAtlasQuery(query), [query])
  const { data, error } = useAtlasData()
  const { evidence } = useAtlasEvidence()
  const { reportingPipelines } = useAtlasReportingPipelines()
  const [selectedInterventionsState, setSelectedInterventions] = useState<Set<string> | null>(() =>
    initialQuery.allInterventions
      ? null
      : new Set(initialQuery.interventions.length ? initialQuery.interventions : [DEFAULT_INTERVENTION]),
  )
  const [excludedDatasetIds, setExcludedDatasetIds] = useState<Set<string>>(() => new Set())
  const [selectedTargetContexts, setSelectedTargetContexts] = useState<Set<string>>(
    () => new Set(TARGET_CONTEXT_ORDER),
  )
  const [tier, setTier] = useState<ReportingTier>(DEFAULT_REPORTING_TIER)
  const [evaluationScope, setEvaluationScope] = useState<EvaluationScope>(initialQuery.evaluationScope)
  const [columnGrouping, setColumnGrouping] = useState<ColumnGrouping>(DEFAULT_COLUMN_GROUPING)
  const [roles, setRoles] = useState<Set<VisiblePublicationRole>>(new Set(VISIBLE_ROLE_ORDER))
  const [yearFrom, setYearFrom] = useState(2019)
  const [yearTo, setYearTo] = useState(DEFAULT_YEAR_TO)
  const [protocolFilters, setProtocolFilters] = useState<ProtocolFilters>(() => initialQuery.protocolFilters)
  const [selection, setSelection] = useState<Selection>(null)
  const [hover, setHover] = useState<Hover>(null)
  const [guideOpen, setGuideOpen] = useState(false)
  const protocolControlsRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const closeOpenPopovers = () => {
      const root = protocolControlsRef.current
      if (!root) return false
      const openMenus = root.querySelectorAll('details[open]')
      if (!openMenus.length) return false
      for (const menu of openMenus) menu.removeAttribute('open')
      return true
    }
    const handlePointerDown = (event: PointerEvent) => {
      if (!protocolControlsRef.current?.contains(event.target as Node)) {
        closeOpenPopovers()
      }
    }
    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key !== 'Escape') return
      if (!closeOpenPopovers()) setSelection(null)
    }
    document.addEventListener('pointerdown', handlePointerDown)
    document.addEventListener('keydown', handleKeyDown)
    return () => {
      document.removeEventListener('pointerdown', handlePointerDown)
      document.removeEventListener('keydown', handleKeyDown)
    }
  }, [])

  const protocolsById = useMemo(
    () => new Map(data?.protocols.map((value) => [value.protocol_id, value]) ?? []), [data],
  )
  const contextsById = useMemo(
    () => new Map(data?.contexts.map((value) => [value.protocol_context_id, value]) ?? []), [data],
  )
  const papersById = useMemo(
    () => new Map(data?.papers.map((value) => [value.paper, value]) ?? []), [data],
  )
  const evidenceById = useMemo(
    () => new Map(evidence?.map((value) => [value.evidence_id, value]) ?? []), [evidence],
  )
  const datasetNamesById = useMemo(
    () => new Map(data?.datasets.map((value) => [value.id, value.name]) ?? []), [data],
  )
  const reportingPipelinesByProtocolId = useMemo(() => {
    const map = new Map<string, ReportingPipeline[]>()
    for (const pipeline of reportingPipelines ?? []) {
      for (const protocolId of splitIds(pipeline.input_protocol_ids)) {
        const list = map.get(protocolId) ?? []
        list.push(pipeline)
        map.set(protocolId, list)
      }
    }
    return map
  }, [reportingPipelines])

  const interventionOptions = useMemo(() => {
    if (!data) return []
    return availableInterventionKeys(data.contexts, protocolsById)
  }, [data, protocolsById])
  const selectedInterventions = useMemo(
    () => selectedInterventionsState ?? new Set(interventionOptions),
    [selectedInterventionsState, interventionOptions],
  )

  useEffect(() => {
    if (!data || typeof window === 'undefined') return
    if (!window.location.hash.startsWith('#/atlas')) return
    const nextQuery = serializeAtlasQuery({
      selectedInterventions,
      interventionOptions,
      evaluationScope,
      protocolFilters,
    })
    const nextHash = nextQuery ? `#/atlas?${nextQuery}` : '#/atlas'
    if (window.location.hash !== nextHash) {
      window.history.replaceState(null, '', nextHash)
    }
  }, [data, selectedInterventions, interventionOptions, evaluationScope, protocolFilters])
  const datasetOptions = useMemo(() => {
    if (!data) return []
    return eligibleDatasetsForInterventions(
      data.datasets, data.contexts, protocolsById, selectedInterventions,
    )
  }, [data, protocolsById, selectedInterventions])
  const selectedDatasetIds = useMemo(() => new Set(
    datasetOptions
      .filter((item) => !excludedDatasetIds.has(item.id))
      .map((item) => item.id),
  ), [datasetOptions, excludedDatasetIds])
  const targetContextDataOptions = useMemo(() => {
    if (!data) return []
    return [...new Set(data.contexts
      .filter((context) => selectedDatasetIds.has(context.dataset)
        && [...selectedInterventions].some((value) => contextHasIntervention(context, value))
        && Boolean(protocolsById.get(context.protocol_id)?.matrix_column))
      .map((context) => context.target_context_data))]
      .sort((left, right) => {
        const leftIndex = TARGET_CONTEXT_ORDER.indexOf(left as (typeof TARGET_CONTEXT_ORDER)[number])
        const rightIndex = TARGET_CONTEXT_ORDER.indexOf(right as (typeof TARGET_CONTEXT_ORDER)[number])
        return (leftIndex === -1 ? 99 : leftIndex) - (rightIndex === -1 ? 99 : rightIndex)
      })
  }, [data, selectedDatasetIds, selectedInterventions, protocolsById])
  const effectiveTargetContexts = useMemo(
    () => new Set(targetContextDataOptions.filter((value) => selectedTargetContexts.has(value))),
    [selectedTargetContexts, targetContextDataOptions],
  )
  const selectedCollection = selectedDatasetIds.size === 1
    ? datasetOptions.find((item) => item.record_kind === 'collection' && selectedDatasetIds.has(item.id))
    : undefined

  const contextRows = useMemo(() => {
    if (!data) return []
    return data.contexts.filter((context) =>
      selectedDatasetIds.has(context.dataset)
      && [...selectedInterventions].some((value) => contextHasIntervention(context, value))
      && effectiveTargetContexts.has(context.target_context_data)
      && tierMatches(context.reporting_tier, tier),
    )
  }, [data, selectedDatasetIds, selectedInterventions, effectiveTargetContexts, tier])

  const allContextProtocols = useMemo(() => {
    const values = new Map<string, WideProtocol>()
    for (const context of contextRows) {
      const protocol = protocolsById.get(context.protocol_id)
      if (!protocol?.matrix_column) continue
      const wide = wideProtocol(protocol)
      if (evaluationScope === 'per-condition' && wide.crossPerturbation !== 'Per condition') continue
      if (evaluationScope === 'cross-condition' && wide.crossPerturbation === 'Per condition') continue
      values.set(wide.id, wide)
    }
    return [...values.values()]
  }, [contextRows, protocolsById, evaluationScope])

  const protocolFilterValues = useMemo(() => {
    const output = {} as Record<ProtocolFilterKey, string[]>
    const familyIndex = new Map(METRIC_FAMILY_ORDER.map((group, index) => [group, index]))
    for (const key of Object.keys(FILTER_LABELS) as ProtocolFilterKey[]) {
      const unique = [...new Set(allContextProtocols.map((item) => item[key]))]
      if (key === 'metricFamily') {
        unique.sort((left, right) =>
          (familyIndex.get(left) ?? 99) - (familyIndex.get(right) ?? 99) || left.localeCompare(right),
        )
      } else if (key === 'metric') {
        unique.sort((left, right) =>
          bandValueExpandedLabel('metric', left).localeCompare(bandValueExpandedLabel('metric', right)),
        )
      } else {
        unique.sort((left, right) => compareBandValues(key, left, right))
      }
      output[key] = unique
    }
    return output
  }, [allContextProtocols])

  const filteredProtocolIds = useMemo(() => new Set(
    allContextProtocols.filter((protocol) =>
      (Object.keys(protocolFilters) as ProtocolFilterKey[]).every((key) => {
        if (key === 'crossPerturbation' && evaluationScope !== 'cross-condition') return true
        return protocolFilters[key].size === 0 || protocolFilters[key].has(protocol[key])
      }),
    ).map((protocol) => protocol.id),
  ), [allContextProtocols, protocolFilters, evaluationScope])

  const roleAndYearPapers = useMemo(() => {
    if (!data) return []
    return data.papers.filter((paper) =>
      roles.has(visiblePublicationRole(paper.publication_role)) &&
      (paper.year === null || (paper.year >= yearFrom && paper.year <= yearTo)),
    )
  }, [data, roles, yearFrom, yearTo])

  const cells = useMemo(() => buildCells(contextRows, protocolsById), [contextRows, protocolsById])
  const visiblePaperIds = useMemo(() => {
    const candidates = new Set(roleAndYearPapers.map((paper) => paper.paper))
    const visible = new Set<string>()
    for (const cell of cells.values()) {
      if (candidates.has(cell.paperId) && filteredProtocolIds.has(cell.wideProtocolId)) visible.add(cell.paperId)
    }
    return visible
  }, [cells, filteredProtocolIds, roleAndYearPapers])
  const visiblePapers = useMemo(
    () => sortPapers(roleAndYearPapers.filter((paper) => visiblePaperIds.has(paper.paper))),
    [roleAndYearPapers, visiblePaperIds],
  )
  const bandOrder = useMemo(() => bandOrderForGrouping(columnGrouping), [columnGrouping])
  const visibleProtocols = useMemo(() => {
    const metadata = new Map(allContextProtocols.map((item) => [item.id, item]))
    const prevalence = new Map<string, Set<string>>()
    for (const cell of cells.values()) {
      if (!visiblePaperIds.has(cell.paperId) || !filteredProtocolIds.has(cell.wideProtocolId)) continue
      const papers = prevalence.get(cell.wideProtocolId) ?? new Set<string>()
      papers.add(cell.paperId)
      prevalence.set(cell.wideProtocolId, papers)
    }
    return sortWideProtocols([...prevalence].map(([id, papers]) => ({
      ...metadata.get(id)!, prevalence: papers.size,
    })), columnGrouping)
  }, [allContextProtocols, cells, columnGrouping, filteredProtocolIds, visiblePaperIds])
  const visibleCountByPaper = useMemo(() => {
    const counts = new Map<string, number>()
    for (const cell of cells.values()) {
      if (filteredProtocolIds.has(cell.wideProtocolId)) counts.set(cell.paperId, (counts.get(cell.paperId) ?? 0) + 1)
    }
    return counts
  }, [cells, filteredProtocolIds])

  function toggleRole(role: VisiblePublicationRole) {
    setRoles((current) => {
      const next = new Set(current)
      if (next.has(role)) next.delete(role)
      else next.add(role)
      return next
    })
    setSelection(null)
  }
  function resetScopeDependentView() {
    setProtocolFilters(emptyFilters())
    setSelection(null)
  }
  function toggleIntervention(value: string) {
    setSelectedInterventions((current) => {
      const next = new Set(current ?? interventionOptions)
      if (next.has(value)) next.delete(value)
      else next.add(value)
      return next
    })
    resetScopeDependentView()
  }
  function selectAllInterventions() {
    setSelectedInterventions(new Set(interventionOptions))
    resetScopeDependentView()
  }
  function selectNoneInterventions() {
    setSelectedInterventions(new Set())
    resetScopeDependentView()
  }
  function toggleDataset(value: string) {
    setExcludedDatasetIds((current) => {
      const next = new Set(current)
      if (next.has(value)) next.delete(value)
      else next.add(value)
      return next
    })
    resetScopeDependentView()
  }
  function selectAllDatasets() {
    const matching = new Set(datasetOptions.map((item) => item.id))
    setExcludedDatasetIds((current) => new Set([...current].filter((id) => !matching.has(id))))
    resetScopeDependentView()
  }
  function selectNoneDatasets() {
    setExcludedDatasetIds((current) => new Set([...current, ...datasetOptions.map((item) => item.id)]))
    resetScopeDependentView()
  }
  function toggleTargetContext(value: string) {
    setSelectedTargetContexts((current) => {
      const next = new Set(current)
      if (next.has(value)) next.delete(value)
      else next.add(value)
      return next
    })
    resetScopeDependentView()
  }
  function selectAllTargetContexts() {
    setSelectedTargetContexts((current) => new Set([...current, ...targetContextDataOptions]))
    resetScopeDependentView()
  }
  function selectNoneTargetContexts() {
    const available = new Set(targetContextDataOptions)
    setSelectedTargetContexts((current) => new Set([...current].filter((value) => !available.has(value))))
    resetScopeDependentView()
  }
  function changeEvaluationScope(nextScope: EvaluationScope) {
    setEvaluationScope(nextScope)
    if (nextScope === 'per-condition') {
      setProtocolFilters((current) => (
        current.crossPerturbation.size
          ? { ...current, crossPerturbation: new Set() }
          : current
      ))
    }
    setSelection(null)
  }
  function toggleProtocolFilter(key: ProtocolFilterKey, value: string) {
    setProtocolFilters((current) => {
      const next = { ...current, [key]: new Set(current[key]) }
      if (next[key].has(value)) next[key].delete(value)
      else next[key].add(value)
      return next
    })
    setSelection(null)
  }

  const handleSelect = useCallback((value: Selection) => {
    setHover(null)
    setSelection(value)
  }, [])

  if (error) return <div className="state-message"><h1>Could not load the atlas</h1><p>{error}</p></div>
  if (!data) return <div className="state-message"><p>Loading curated evidence…</p></div>

  const selectedPaper = selection?.type === 'paper' ? papersById.get(selection.paperId) : undefined
  const selectedCell = selection?.type === 'cell' ? selection.cell : undefined

  return (
    <div className="atlas-app">
      <h1 className="sr-only">Evaluation Atlas</h1>

      <section className="control-panel" aria-label="Matrix controls">
        <AtlasScopeFilters
          interventionOptions={interventionOptions}
          selectedInterventions={selectedInterventions}
          onToggleIntervention={toggleIntervention}
          onSelectAllInterventions={selectAllInterventions}
          onSelectNoneInterventions={selectNoneInterventions}
          datasets={datasetOptions}
          selectedDatasetIds={selectedDatasetIds}
          onToggleDataset={toggleDataset}
          onSelectAllDatasets={selectAllDatasets}
          onSelectNoneDatasets={selectNoneDatasets}
          targetContextOptions={targetContextDataOptions}
          selectedTargetContexts={effectiveTargetContexts}
          onToggleTargetContext={toggleTargetContext}
          onSelectAllTargetContexts={selectAllTargetContexts}
          onSelectNoneTargetContexts={selectNoneTargetContexts}
        />
        {selectedCollection ? <p className="collection-notice">
          <strong>Dataset collection.</strong> {selectedCollection.collection_details}
          {selectedCollection.constituent_dataset_ids.length
            ? ` Registered members (${selectedCollection.constituent_scope}): ${selectedCollection.constituent_dataset_ids.map((id) => datasetNamesById.get(id) ?? formatToken(id)).join(', ')}.`
            : ` Registered membership is ${selectedCollection.constituent_scope}; no local constituent records are listed yet.`}
        </p> : null}
        <div className="protocol-controls" ref={protocolControlsRef}>
          <div className="column-grouping-control atlas-scope-control" role="group" aria-label="Comparison scope">
            <span className="protocol-filter-label">Scope</span>
            <div className="segmented-control">
              <button
                type="button"
                aria-pressed={evaluationScope === 'per-condition'}
                className={evaluationScope === 'per-condition' ? 'is-active' : ''}
                onClick={() => changeEvaluationScope('per-condition')}
              >Per-condition</button>
              <button
                type="button"
                aria-pressed={evaluationScope === 'cross-condition'}
                className={evaluationScope === 'cross-condition' ? 'is-active' : ''}
                onClick={() => changeEvaluationScope('cross-condition')}
              >Cross-condition</button>
            </div>
          </div>
          <span className="protocol-filter-label">Protocol filters</span>
          {(evaluationScope === 'cross-condition'
            ? PRIMARY_PROTOCOL_FILTERS
            : PRIMARY_PROTOCOL_FILTERS.filter((key) => key !== 'crossPerturbation')
          ).map((key) => <MultiFilter
            key={key} filterKey={key} values={protocolFilterValues[key]}
            selected={protocolFilters[key]} onChange={toggleProtocolFilter}
          />)}
          <details className="more-filters" onToggle={closeSiblingDetails}>
            <summary>More filters{SECONDARY_PROTOCOL_FILTERS.reduce((count, key) => count + protocolFilters[key].size, 0) ? (
              <span>{SECONDARY_PROTOCOL_FILTERS.reduce((count, key) => count + protocolFilters[key].size, 0)}</span>
            ) : null}</summary>
            <div className="more-filter-popover">
              {SECONDARY_PROTOCOL_FILTERS.map((key) => <MultiFilter
                key={key} filterKey={key} values={protocolFilterValues[key]}
                selected={protocolFilters[key]} onChange={toggleProtocolFilter}
              />)}
            </div>
          </details>
          {Object.values(protocolFilters).some((value) => value.size) ? <button
            className="clear-button" type="button" onClick={() => setProtocolFilters(emptyFilters())}
          >Clear protocol filters</button> : null}
          <details className="more-filters atlas-view-options" onToggle={closeSiblingDetails}>
            <summary>View options</summary>
            <div className="atlas-view-options-popover">
              <label><span>Reporting tier</span><select value={tier} onChange={(event) => setTier(event.target.value as ReportingTier)}>
                <option value="main_and_supplementary">All reported</option>
                <option value="main">Only main</option>
                <option value="supplementary">Only supplementary</option>
              </select></label>
              <label><span>Publication year</span><span className="atlas-view-year-range">
                <input type="number" min="2010" max="2030" value={yearFrom} onChange={(event) => setYearFrom(Number(event.target.value))} />
                <i>–</i>
                <input type="number" min="2010" max="2030" value={yearTo} onChange={(event) => setYearTo(Number(event.target.value))} />
              </span></label>
              <fieldset><legend>Publication role</legend>{VISIBLE_ROLE_ORDER.map((role) => <label key={role}>
                <input type="checkbox" checked={roles.has(role)} onChange={() => toggleRole(role)} />
                {ROLE_LABELS[role]}
              </label>)}</fieldset>
            </div>
          </details>
          <div className="column-grouping-control" role="group" aria-label="Column grouping">
            <span className="protocol-filter-label">Group by</span>
            <div className="segmented-control">
              <button
                type="button"
                aria-pressed={columnGrouping === 'metric-grouped'}
                className={columnGrouping === 'metric-grouped' ? 'is-active' : ''}
                onClick={() => setColumnGrouping('metric-grouped')}
              >Metric</button>
              <button
                type="button"
                aria-pressed={columnGrouping === 'representation-first'}
                className={columnGrouping === 'representation-first' ? 'is-active' : ''}
                onClick={() => setColumnGrouping('representation-first')}
              >Representation</button>
            </div>
          </div>
          <div className="matrix-intro">
            <p><strong>{visiblePapers.length}</strong> sources · <strong>{visibleProtocols.length}</strong> protocols</p>
            <p className="matrix-use-key"><span className="matrix-use-swatch" aria-hidden="true" /><span className="sr-only">Filled cell means </span>reported use</p>
            <div className="matrix-intro-actions">
              <p className="matrix-hint">Hover to preview · Click paper or cell for details</p>
              <p className="matrix-touch-hint">Tap paper or cell for details</p>
              <button
                className="atlas-guide-toggle"
                type="button"
                aria-expanded={guideOpen}
                aria-controls="atlas-reading-guide"
                onClick={() => setGuideOpen((open) => !open)}
              >? Guide</button>
            </div>
          </div>
        </div>
      </section>

      {guideOpen ? <section className="atlas-guide" id="atlas-reading-guide" aria-label="How to read the evaluation matrix">
        <div className="atlas-guide-introduction">
          <div className="atlas-guide-facts">
            <div><strong>Choose the comparison.</strong><span>Intervention, dataset, and target-context data define the view; the other controls narrow it.</span></div>
            <div>
              <strong>Read the protocol ribbon.</strong>
              <span>Each column is one evaluation protocol configuration. Read its stacked bands from top to bottom: they describe how predictions and observations are represented (<a className="atlas-guide-inline-link" href="#/framework/representation">Representation</a>) and compared (<a className="atlas-guide-inline-link" href="#/framework/metrics">Metrics</a>). Colors distinguish categories.</span>
            </div>
            <div><strong>Read sources and cells.</strong><span>Each row is an evidence-backed source. A filled cell means that the source reported using that protocol in the selected context.</span></div>
            <div><strong>Inspect the evidence.</strong><span>Hover for a preview and click to view details. For the full schema, controlled vocabularies, and metric registries, open the <a className="atlas-guide-inline-link" href="#/framework/ontology#vocabularies">Technical Ontology Explorer</a>.</span></div>
          </div>
        </div>

        <figure className="atlas-guide-example">
          <figcaption>Changing one component creates a different evaluation protocol.</figcaption>
          <div className="atlas-guide-grid" aria-label="Two example protocol columns that differ in target-gene policy and metric">
            <span className="atlas-guide-grid-corner">Protocol component</span>
            <strong>Protocol A</strong>
            <strong>Protocol B</strong>
            {bandOrder.map((key) => {
              const row = GUIDE_PROTOCOL_ROWS.find((item) => item.key === key)!
              const recessed = bandValueTone(row.colorValue) === 'recessed'
              const colored = !recessed
              const firstStyle = colored
                ? ({ '--band-accent': colorFor(row.colorKey, row.colorValue) } as CSSProperties)
                : undefined
              const secondStyle = colored
                ? ({ '--band-accent': colorFor(row.colorKey, row.secondColorValue ?? row.colorValue) } as CSSProperties)
                : undefined
              return (
                <div className="atlas-guide-grid-row" key={row.label}>
                  <span className="atlas-guide-component">{row.label}</span>
                  <span
                    className={`atlas-guide-value ${recessed ? 'recessed' : ''} ${colored ? 'colored' : ''}`}
                    style={firstStyle}
                  >{row.first}</span>
                  <span
                    className={`atlas-guide-value ${recessed ? 'recessed' : ''} ${colored ? 'colored' : ''} ${row.changed ? 'changed' : ''}`}
                    style={secondStyle}
                  >{row.second}</span>
                </div>
              )
            })}
          </div>
        </figure>

      </section> : null}

      <div className={`workspace ${selection ? 'has-panel' : ''}`}>
        <section className="matrix-scroll" aria-label="Evaluation protocol matrix">
          <Matrix
            papers={visiblePapers} protocols={visibleProtocols} cells={cells}
            visibleCountByPaper={visibleCountByPaper} onHover={setHover}
            onSelect={handleSelect}
            bandOrder={bandOrder}
            emptyTitle={selectedInterventions.size === 0 || selectedDatasetIds.size === 0 || effectiveTargetContexts.size === 0
              ? 'No task filters selected'
              : undefined}
            emptyMessage={selectedInterventions.size === 0 || selectedDatasetIds.size === 0 || effectiveTargetContexts.size === 0
              ? 'Select at least one intervention, dataset, and target-context data option above to display matching protocols.'
              : undefined}
          />
        </section>
        {selection ? <aside className="detail-panel">
          <button className="close-panel" type="button" onClick={() => setSelection(null)} aria-label="Close details">×</button>
          {selectedPaper ? <PaperDetails paper={selectedPaper} visibleCount={visibleCountByPaper.get(selectedPaper.paper) ?? 0} />
            : selectedCell ? <CellDetails
              cell={selectedCell} paper={papersById.get(selectedCell.paperId)}
              protocolsById={protocolsById} contextsById={contextsById} evidenceById={evidenceById}
              datasetNamesById={datasetNamesById}
              reportingPipelinesByProtocolId={reportingPipelinesByProtocolId}
            /> : null}
        </aside> : null}
      </div>
      {hover ? <HoverCard hover={hover} protocolsById={protocolsById} evidenceById={evidenceById} /> : null}
    </div>
  )
}
