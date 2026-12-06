import { useState } from 'react'
import {
  CROSS_CONDITION_AXES, displayToken, formatToken, itemTypeLabel, paperLabel, protocolValueLabel,
  ROLE_SINGULAR_LABELS, splitIds, targetContextDataLabel, wideProtocolTitle,
} from './model'
import type { Evidence, MatrixCell, Paper, Protocol, ProtocolContext, ReportingPipeline } from './types'
import type { Hover } from './ui-types'

type JsonObject = Record<string, unknown>

const COMPARISON_OPERATORS: Record<string, string> = {
  lt: '<',
  le: '≤',
  lte: '≤',
  gt: '>',
  ge: '≥',
  gte: '≥',
  eq: '=',
  ne: '≠',
}

function parsed(value: string): JsonObject | null {
  if (!value) return null
  try { return JSON.parse(value) as JsonObject } catch { return null }
}

function parsedArray(value: string): JsonObject[] {
  if (!value) return []
  try {
    const out = JSON.parse(value) as unknown
    return Array.isArray(out) ? out as JsonObject[] : []
  } catch {
    return []
  }
}

function displayValue(value: unknown, fieldKey = ''): string {
  if (value === null || value === undefined || value === '') return 'Not specified'
  if (Array.isArray(value)) return value.length ? value.map((item) => displayValue(item)).join(', ') : 'None'
  if (typeof value === 'object') {
    return Object.entries(value as JsonObject)
      .map(([key, item]) => `${displayToken(key)}: ${displayValue(item, key)}`)
      .join(' · ')
  }
  if (typeof value === 'number') return value.toLocaleString('en-US')
  if (typeof value === 'boolean') return value ? 'Yes' : 'No'
  const text = String(value)
  if (fieldKey === 'operator' && COMPARISON_OPERATORS[text.toLowerCase()]) {
    return COMPARISON_OPERATORS[text.toLowerCase()]
  }
  if (text === 'protocol_de_definition') return 'See evaluated DE definition below'
  if (/^[A-Za-z0-9_-]+$/.test(text)) return displayToken(text)
  return text
}

function representationFieldValue(key: string, value: unknown): string {
  if (key === 'target' && value && typeof value === 'object' && !Array.isArray(value)) {
    const target = value as JsonObject
    if (target.strategy === 'fixed' && typeof target.value === 'number') {
      return `Fixed at ${target.value.toLocaleString('en-US')} counts per cell`
    }
    if (target.strategy === 'median' || target.strategy === 'median_input_total') {
      return 'Median total counts per cell'
    }
    if (target.strategy === 'not_applicable') {
      return 'Not applicable (method-specific scaling)'
    }
    if (target.strategy === 'unknown') {
      return 'Unknown target total'
    }
    if (target.strategy === 'other') {
      if (target.value !== null && target.value !== undefined) return String(target.value)
      if (target.details) return String(target.details)
      return 'Other target total'
    }
  }
  if (key === 'base' && value === 'e') return 'Natural logarithm (e)'
  if (key === 'statistic' && typeof value === 'string') {
    return protocolValueLabel('geneOtherStat', value)
  }
  if (key === 'target_space' && typeof value === 'string') {
    return protocolValueLabel('space', value)
  }
  if (key === 'reference_population' && typeof value === 'string') {
    return protocolValueLabel('referencePopulation', value)
  }
  return displayValue(value, key)
}

function extractGeneOtherStat(
  observed: JsonObject | null,
  predicted: JsonObject | null,
): string {
  for (const rep of [observed, predicted]) {
    const steps = Array.isArray(rep?.steps) ? (rep.steps as JsonObject[]) : []
    for (let index = steps.length - 1; index >= 0; index -= 1) {
      const step = steps[index]
      if (step.operation === 'compute_gene_other_stat' && typeof step.statistic === 'string' && step.statistic.trim()) {
        return step.statistic.trim()
      }
    }
  }
  return ''
}

function representationDetails(value: unknown): string {
  if (typeof value === 'string') {
    const normalizedLog = value.match(/^library-size-(\d+)\s*\+\s*log1p(?:\s*\+\s*(\d+)\s+HVGs?)?$/i)
    if (normalizedLog) {
      const [, librarySize, hvgCount] = normalizedLog
      const base = `Counts were normalized to ${Number(librarySize).toLocaleString('en-US')} per cell and transformed with log(1 + x)`
      return hvgCount
        ? `${base}; ${Number(hvgCount).toLocaleString('en-US')} highly variable genes were retained.`
        : `${base}.`
    }
  }
  return displayValue(value)
}

function formatFeatureCount(value: string): string {
  const trimmed = value.trim()
  if (!trimmed) return ''
  return /^\d+$/.test(trimmed) ? Number(trimmed).toLocaleString('en-US') : trimmed
}

function featureRankingSummary(value: string): string {
  if (!value) return ''
  if (value === 'other') return 'Other ranking criterion'
  return `Ranked by ${protocolValueLabel('featureRanking', value).toLowerCase()}`
}

function featureUniverseSummary(protocol: Protocol): string {
  if (!protocol.feature_universe_set) return ''
  const setLabels: Record<string, string> = {
    hvg: 'HVGs',
    heg: 'HEGs',
    deg: 'DEGs',
    HVG: 'HVGs',
    HEG: 'HEGs',
    DEG: 'DEGs',
  }
  const setLabel = setLabels[protocol.feature_universe_set]
    ?? protocolValueLabel('featureSet', protocol.feature_universe_set).toLowerCase()
  const count = formatFeatureCount(protocol.feature_universe_k)
  const base = count ? `Within ${count} ${setLabel}` : `Within ${setLabel}`
  const ranking = protocol.feature_universe_ranking
  if (ranking && ranking !== 'unknown' && ranking !== 'other') {
    return `${base} (${displayToken(ranking).toLowerCase()})`
  }
  return base
}

function featureSetSummary(protocol: Protocol): string {
  return [
    protocolValueLabel('featureSet', protocol.feature_set),
    formatFeatureCount(protocol.feature_k),
    featureRankingSummary(protocol.feature_ranking_basis),
    featureUniverseSummary(protocol),
  ].filter(Boolean).join(' · ')
}

function targetPolicySummary(protocol: Protocol): string {
  const parts = [protocolValueLabel('targetPolicy', protocol.target_gene_policy)]
  const stage = protocol.target_policy_exclusion_stage?.trim() ?? ''
  const backfill = protocol.target_policy_backfill?.trim() ?? ''
  if (stage && stage !== 'not_applicable') {
    parts.push(protocolValueLabel('targetExclusionStage', stage))
  }
  if (backfill && backfill !== 'not_applicable') {
    parts.push(protocolValueLabel('targetPolicyBackfill', backfill))
  }
  return parts.join(' · ')
}

function referenceConstructionSummary(protocol: Protocol): string {
  const parts: string[] = [
    protocolValueLabel('referencePopulation', protocol.reference_population || 'none'),
  ]
  const matchingPolicy = (protocol.reference_matching_policy ?? '').trim()
  const factors = splitIds(protocol.reference_matching_factors ?? '')
  if (matchingPolicy === 'matched' && factors.length) {
    const factorLabels = factors
      .map((item) => protocolValueLabel('referenceMatchingFactor', item, 'compact').toLowerCase())
      .join(', ')
    parts.push(`Matched (${factorLabels})`)
  } else if (matchingPolicy) {
    parts.push(protocolValueLabel('referenceMatchingPolicy', matchingPolicy, 'compact'))
  }
  const pairing = (protocol.reference_pairing ?? '').trim()
  if (pairing) {
    parts.push(protocolValueLabel('referencePairing', pairing, 'compact'))
  }
  const sampling = (protocol.reference_sampling ?? '').trim()
  const sampleSize = (protocol.reference_sample_size ?? '').trim()
  if (sampling === 'fixed_count' && sampleSize) {
    parts.push(`${formatFeatureCount(sampleSize)} sampled cells`)
  } else if (sampling) {
    parts.push(protocolValueLabel('referenceSampling', sampling, 'compact'))
  }
  return parts.join(' · ')
}

const CONFIDENCE_LABELS: Record<string, string> = {
  explicit: 'Evidence: explicitly reported',
  code_backed: 'Evidence: code-backed',
  inferred: 'Evidence: curator inference',
  uncertain: 'Evidence: uncertain',
}

function confidenceLabel(value: string) {
  return CONFIDENCE_LABELS[value] ?? `Evidence: ${formatToken(value)}`
}

function cellSampleSizeSummary(protocol: Protocol): string {
  const policy = (protocol.cell_sample_size_policy ?? '').trim()
  if (!policy) return ''
  const parts: string[] = [protocolValueLabel('cellSampleSizePolicy', policy)]
  const nCells = (protocol.cell_sample_size_n ?? '').trim()
  if (nCells) {
    parts.push(`${formatFeatureCount(nCells)} cells`)
  }
  if (protocol.cell_sample_size_equal_guaranteed === 'true') {
    parts.push('equal counts guaranteed')
  } else if (protocol.cell_sample_size_equal_guaranteed === 'false') {
    parts.push('equal counts not guaranteed')
  }
  return parts.join(' · ')
}

function evidencePresentation(sourceType: string) {
  if (sourceType === 'paper') return { kind: 'paper', label: 'Paper' }
  if (sourceType === 'supplement') return { kind: 'supplement', label: 'Supplement' }
  if (sourceType === 'dataset') return { kind: 'dataset', label: 'Dataset' }
  if (sourceType === 'source_data') return { kind: 'source-data', label: 'Source data' }
  if (sourceType === 'project_documentation' || sourceType === 'documentation') {
    return { kind: 'documentation', label: 'Documentation' }
  }
  if (sourceType === 'code') return { kind: 'code', label: 'Code' }
  return { kind: 'other', label: formatToken(sourceType || 'Other evidence') }
}

export function PaperDetails({ paper, visibleCount }: { paper: Paper; visibleCount: number }) {
  return (
    <div className="details-content">
      <p className="detail-type">{ROLE_SINGULAR_LABELS[paper.publication_role]}</p>
      <h2>{paper.title}</h2>
      <p className="authors">{paper.authors_display || 'Authorship not recorded'}</p>
      <dl className="metadata-list">
        <div><dt>Date</dt><dd>{paper.date || 'Not recorded'}</dd></div>
        <div><dt>Venue</dt><dd>{paper.venue || itemTypeLabel(paper.item_type)}</dd></div>
        <div><dt>Visible protocols</dt><dd>{visibleCount}</dd></div>
        {paper.citation_count !== null ? (
          <div><dt>Citations</dt><dd>{paper.citation_count} · {paper.citation_source}</dd></div>
        ) : null}
      </dl>
      {paper.notes.length ? (
        <div className="paper-notes">{paper.notes.map((note) => <p key={note}>{note}</p>)}</div>
      ) : null}
      <div className="source-links">
        {paper.doi ? <a href={`https://doi.org/${paper.doi}`} target="_blank" rel="noreferrer">DOI</a> : null}
        {paper.url ? <a href={paper.url} target="_blank" rel="noreferrer">Source</a> : null}
        {paper.repository_url ? <a href={paper.repository_url} target="_blank" rel="noreferrer">Repository</a> : null}
      </div>
    </div>
  )
}

function weightingNote(protocol: Protocol): string {
  const parts: string[] = []
  if (protocol.weight_data) parts.push(`Computed from ${displayToken(protocol.weight_data).toLowerCase()}`)
  if (protocol.weight_reference && protocol.weight_reference !== 'none') {
    parts.push(`reference: ${protocolValueLabel('referencePopulation', protocol.weight_reference).toLowerCase()}`)
  }
  if (protocol.weight_transform) parts.push(protocol.weight_transform)
  return parts.join(' · ')
}

const PREVIEW_CONTEXT_COUNT = 3

function ProtocolContextList({ lines }: { lines: string[] }) {
  const [expanded, setExpanded] = useState(false)
  const collapsible = lines.length > PREVIEW_CONTEXT_COUNT
  const visible = collapsible && !expanded ? lines.slice(0, PREVIEW_CONTEXT_COUNT) : lines
  const hiddenCount = lines.length - PREVIEW_CONTEXT_COUNT
  return (
    <>
      <ul className="protocol-context-list">
        {visible.map((line) => <li key={line}>{line}</li>)}
      </ul>
      {collapsible ? (
        <button
          type="button"
          className="protocol-context-toggle"
          aria-expanded={expanded}
          onClick={() => setExpanded((current) => !current)}
        >
          {expanded ? 'Show fewer' : `Show all ${lines.length} (+${hiddenCount} more)`}
        </button>
      ) : null}
    </>
  )
}

function formatMechanismLabel(value: string): string {
  return protocolValueLabel('interventionMechanism', value, 'compact')
}

function contextLine(
  ctx: ProtocolContext,
  datasetNamesById?: Map<string, string>,
): string {
  const dataset = datasetNamesById?.get(ctx.dataset) || ctx.dataset_reported || formatToken(ctx.dataset)
  const extras: string[] = []
  if (ctx.intervention_mechanisms) {
    extras.push(splitIds(ctx.intervention_mechanisms).map(formatMechanismLabel).join(', '))
  }
  if (ctx.target_context_data) extras.push(targetContextDataLabel(ctx.target_context_data))
  if (ctx.target_context_combination_component_support) {
    extras.push(`component support: ${formatToken(ctx.target_context_combination_component_support)}`)
  }
  if (ctx.subset_details) {
    extras.push(ctx.subset_details)
  }
  return extras.length ? `${dataset} (${extras.join(' · ')})` : dataset
}

export function CellDetails({
  cell, paper, protocolsById, contextsById, evidenceById, datasetNamesById, reportingPipelinesByProtocolId,
}: {
  cell: MatrixCell
  paper?: Paper
  protocolsById: Map<string, Protocol>
  contextsById: Map<string, ProtocolContext>
  evidenceById: Map<string, Evidence>
  datasetNamesById?: Map<string, string>
  reportingPipelinesByProtocolId?: Map<string, ReportingPipeline[]>
}) {
  const protocols = cell.protocolIds.map((id) => protocolsById.get(id)).filter(Boolean) as Protocol[]
  const contexts = cell.contextIds.map((id) => contextsById.get(id)).filter(Boolean) as ProtocolContext[]
  const contextEvidenceIds = new Set(contexts.flatMap((context) => splitIds(context.evidence_ids)))
  const contextEvidence = [...contextEvidenceIds]
    .map((id) => evidenceById.get(id)).filter(Boolean) as Evidence[]
  const displayTitle = protocols[0] ? wideProtocolTitle(protocols[0]) : formatToken(cell.wideProtocolId)
  return (
    <div className="details-content">
      <p className="detail-type">Evaluation protocol</p>
      <h2>{displayTitle}</h2>
      {paper ? <p className="paper-reference">{paperLabel(paper)} · {paper.title}</p> : null}
      <div className="status-row">
        {[...new Set(protocols.map((item) => item.confidence).filter(Boolean))]
          .map((status) => <span key={status}>{confidenceLabel(status)}</span>)}
      </div>
      <section>
        <h3>Exact implementations ({protocols.length})</h3>
        {protocols.map((protocol) => {
          const protocolEvidenceIds = new Set(splitIds(protocol.evidence_ids))
          const evidence = [...protocolEvidenceIds]
            .map((id) => evidenceById.get(id)).filter(Boolean) as Evidence[]
          const protocolContexts = contexts.filter((ctx) => ctx.protocol_id === protocol.protocol_id)
          const uniqueContextLines = [...new Set(protocolContexts.map((ctx) => contextLine(ctx, datasetNamesById)))]
          const pipelines = reportingPipelinesByProtocolId?.get(protocol.protocol_id) ?? []
          const observed = parsed(protocol.observed_representation)
          const predicted = parsed(protocol.predicted_representation)
          const geneStat = extractGeneOtherStat(observed, predicted)
          const sameRepresentation = protocol.observed_representation === protocol.predicted_representation
          const featureDe = parsed(protocol.feature_de_definition)
          const deDefinition = parsed(protocol.de_definition)
          const weightExtra = weightingNote(protocol)
          const targetPolicyEvidence = splitIds(protocol.target_policy_evidence_ids ?? '')
            .map((id) => evidenceById.get(id)).filter(Boolean) as Evidence[]
          const hasTargetPolicyNotes = Boolean(
            protocol.target_policy_details || protocol.target_policy_unresolved_reason,
          )
          const referenceEvidence = splitIds(protocol.reference_construction_evidence_ids ?? '')
            .map((id) => evidenceById.get(id)).filter(Boolean) as Evidence[]
          const hasReferenceDetailsBlock = Boolean(
            protocol.reference_construction_unresolved_reason
            || referenceEvidence.length
            || (protocol.reference_details && (protocol.reference_matching_policy || protocol.reference_pairing)),
          )
          const cellSampleSizeEvidence = splitIds(protocol.cell_sample_size_evidence_ids ?? '')
            .map((id) => evidenceById.get(id)).filter(Boolean) as Evidence[]
          const hasCellSampleSizeDetails = Boolean(
            protocol.cell_sample_size_details
            || protocol.cell_sample_size_unresolved_reason
            || cellSampleSizeEvidence.length,
          )
          const hasDiscrepancy = protocol.code_review_has_discrepancy === 'true'
          const discrepancyKinds = splitIds(protocol.code_review_discrepancy_kinds ?? '')
          const discrepancyImpact = (protocol.code_review_discrepancy_ranking_impact ?? '').trim()
          const discrepancyEvidence = splitIds(protocol.code_review_discrepancy_evidence_ids ?? '')
            .map((id) => evidenceById.get(id)).filter(Boolean) as Evidence[]
          const discrepancySummary = (protocol.code_review_discrepancy_summary ?? '').trim()
          return (
            <article className="atomic-protocol" key={protocol.protocol_id}>
              <p className="reported-metric-label">Reported metric</p>
              <h4>{protocol.metric_reported || 'Not specified'}</h4>
              <dl className="compact-list">
                <div><dt>Canonical metric</dt><dd>{displayToken(protocol.metric_canonical)}</dd></div>
                {uniqueContextLines.length ? (
                  <div>
                    <dt>Datasets &amp; contexts</dt>
                    <dd>
                      <ProtocolContextList lines={uniqueContextLines} />
                    </dd>
                  </div>
                ) : null}
                <div><dt>Representation</dt><dd>{protocolValueLabel('population', protocol.population)}</dd></div>
                {geneStat ? (
                  <div><dt>Gene statistic</dt><dd>{protocolValueLabel('geneOtherStat', geneStat)}</dd></div>
                ) : null}
                <div><dt>Feature space</dt><dd>{protocolValueLabel('space', protocol.space)}</dd></div>
                <div><dt>Centering</dt><dd>{protocol.centering && protocol.centering !== 'uncentered' ? 'Yes' : 'No'}</dd></div>
                <div>
                  <dt>Reference population</dt>
                  <dd>{referenceConstructionSummary(protocol)}</dd>
                  {hasReferenceDetailsBlock ? (
                    <dd className="detail-full-row">
                      <details className="structured-details">
                        <summary>Reference construction details</summary>
                        <div className="structured-details-body">
                          {protocol.reference_details ? <p>{protocol.reference_details}</p> : null}
                          {protocol.reference_construction_unresolved_reason ? (
                            <p><strong>Unresolved reason.</strong> {protocol.reference_construction_unresolved_reason}</p>
                          ) : null}
                          {referenceEvidence.length ? (
                            <div className="component-evidence">
                              {referenceEvidence.map((item) => (
                                <a key={item.evidence_id} href={item.permalink || item.source_url} target="_blank" rel="noreferrer">
                                  {evidencePresentation(item.source_type).label}: {item.locator || item.file_path || item.evidence_id}
                                </a>
                              ))}
                            </div>
                          ) : null}
                        </div>
                      </details>
                    </dd>
                  ) : null}
                </div>
                {!hasReferenceDetailsBlock && protocol.reference_details ? (
                  <div><dt>Reference details</dt><dd>{protocol.reference_details}</dd></div>
                ) : null}
                <div>
                  <dt>Feature set</dt>
                  <dd>
                    <span className="detail-headline">{featureSetSummary(protocol)}</span>
                    {protocol.feature_details ? <p className="detail-note">{protocol.feature_details}</p> : null}
                  </dd>
                  {featureDe ? (
                    <dd className="detail-full-row">
                      <StructuredDetails title="DE selection details" value={featureDe} />
                    </dd>
                  ) : null}
                </div>
                <div>
                  <dt>Target-gene policy</dt>
                  <dd>{targetPolicySummary(protocol)}</dd>
                  {hasTargetPolicyNotes ? (
                    <dd className="detail-full-row">
                      <details className="structured-details">
                        <summary>Target-gene policy details</summary>
                        <div className="structured-details-body">
                          {protocol.target_policy_exclusion_stage || protocol.target_policy_backfill ? (
                            <p>
                              {protocol.target_policy_exclusion_stage ? (
                                <>
                                  <strong>Exclusion stage.</strong>{' '}
                                  {protocolValueLabel('targetExclusionStage', protocol.target_policy_exclusion_stage)}
                                  {protocol.target_policy_backfill ? ' · ' : ''}
                                </>
                              ) : null}
                              {protocol.target_policy_backfill ? (
                                <>
                                  <strong>Backfill.</strong>{' '}
                                  {protocolValueLabel('targetPolicyBackfill', protocol.target_policy_backfill)}
                                </>
                              ) : null}
                            </p>
                          ) : null}
                          {protocol.target_policy_details ? <p>{protocol.target_policy_details}</p> : null}
                          {protocol.target_policy_unresolved_reason ? (
                            <p><strong>Unresolved reason.</strong> {protocol.target_policy_unresolved_reason}</p>
                          ) : null}
                          {targetPolicyEvidence.length ? (
                            <div className="component-evidence">
                              {targetPolicyEvidence.map((item) => (
                                <a key={item.evidence_id} href={item.permalink || item.source_url} target="_blank" rel="noreferrer">
                                  {evidencePresentation(item.source_type).label}: {item.locator || item.file_path || item.evidence_id}
                                </a>
                              ))}
                            </div>
                          ) : null}
                        </div>
                      </details>
                    </dd>
                  ) : null}
                </div>
                {protocol.cell_sample_size_policy ? (
                  <div>
                    <dt>Cell sample size</dt>
                    <dd>{cellSampleSizeSummary(protocol)}</dd>
                    {hasCellSampleSizeDetails ? (
                      <dd className="detail-full-row">
                        <details className="structured-details">
                          <summary>Cell sample-size details</summary>
                          <div className="structured-details-body">
                            {protocol.cell_sample_size_details ? <p>{protocol.cell_sample_size_details}</p> : null}
                            {protocol.cell_sample_size_unresolved_reason ? (
                              <p><strong>Unresolved reason.</strong> {protocol.cell_sample_size_unresolved_reason}</p>
                            ) : null}
                            {cellSampleSizeEvidence.length ? (
                              <div className="component-evidence">
                                {cellSampleSizeEvidence.map((item) => (
                                  <a key={item.evidence_id} href={item.permalink || item.source_url} target="_blank" rel="noreferrer">
                                    {evidencePresentation(item.source_type).label}: {item.locator || item.file_path || item.evidence_id}
                                  </a>
                                ))}
                              </div>
                            ) : null}
                          </div>
                        </details>
                      </dd>
                    ) : null}
                  </div>
                ) : null}
                <div>
                  <dt>Feature weighting</dt>
                  <dd>
                    <span className="detail-headline">
                      {protocolValueLabel('weighting', protocol.weighting)}
                      {protocol.weight_source ? ` · ${protocolValueLabel('weightSource', protocol.weight_source)}` : ''}
                    </span>
                    {weightExtra ? <p className="detail-note">{weightExtra}</p> : null}
                  </dd>
                </div>
                <div><dt>Metric family</dt><dd>{protocolValueLabel('metricFamily', protocol.metric_family)}</dd></div>
                {protocol.comparison_axis ? (
                  <div>
                    <dt>Comparison axis</dt>
                    <dd>{protocolValueLabel('comparisonAxis', protocol.comparison_axis, 'compact')}</dd>
                  </div>
                ) : null}
                <div>
                  <dt>Comparison scope</dt>
                  <dd>
                    {protocol.cross_perturbation_group
                      ? protocolValueLabel('crossPerturbation', protocol.cross_perturbation_group)
                      : protocol.comparison_axis && CROSS_CONDITION_AXES.has(protocol.comparison_axis)
                        ? protocolValueLabel('crossPerturbation', protocol.comparison_axis)
                        : protocolValueLabel('crossPerturbation', '')}
                    {protocol.cross_perturbation_method
                      ? ` · ${protocolValueLabel('crossPerturbationMethod', protocol.cross_perturbation_method, 'compact')}`
                      : ''}
                  </dd>
                </div>
                {protocol.discrimination_distance_metric ? (
                  <div>
                    <dt>Discrimination setup</dt>
                    <dd>
                      <span className="detail-headline">
                        {[
                          `Distance: ${protocolValueLabel('discriminationDistanceMetric', protocol.discrimination_distance_metric, 'compact')}`,
                          protocol.discrimination_candidate_pool
                            ? `Pool: ${protocolValueLabel('discriminationCandidatePool', protocol.discrimination_candidate_pool, 'compact')}`
                            : '',
                          protocol.discrimination_tie_handling
                            ? `Ties: ${protocolValueLabel('discriminationTieHandling', protocol.discrimination_tie_handling, 'compact')}`
                            : '',
                          protocol.discrimination_rank_denominator && protocol.discrimination_rank_denominator !== 'not_applicable'
                            ? `Denominator: ${protocolValueLabel('discriminationRankDenominator', protocol.discrimination_rank_denominator, 'compact')}`
                            : '',
                        ].filter(Boolean).join(' · ')}
                      </span>
                      {protocol.discrimination_details ? <p className="detail-note">{protocol.discrimination_details}</p> : null}
                    </dd>
                  </div>
                ) : null}
                {protocol.discrimination_top_k?.trim() ? (
                  <div>
                    <dt>Top-K cutoff</dt>
                    <dd>Top-{protocol.discrimination_top_k.trim()}</dd>
                  </div>
                ) : null}
                <div><dt>Code review</dt><dd>{protocolValueLabel('codeReview', protocol.code_review_outcome)}</dd></div>
              </dl>
              {hasDiscrepancy ? (
                <aside className="discrepancy-callout" aria-label="Paper–code discrepancy">
                  <div className="discrepancy-header">
                    <span className="discrepancy-title">Paper–code discrepancy</span>
                    {discrepancyImpact ? (
                      <span className={`discrepancy-impact-badge impact-${discrepancyImpact.replaceAll('_', '-')}`}>
                        {protocolValueLabel('discrepancyRankingImpact', discrepancyImpact, 'expanded')}
                      </span>
                    ) : null}
                  </div>
                  {discrepancyKinds.length ? (
                    <div className="discrepancy-badges">
                      {discrepancyKinds.map((kind) => (
                        <span className="discrepancy-kind-badge" key={kind}>
                          {protocolValueLabel('discrepancyKind', kind, 'compact')}
                        </span>
                      ))}
                    </div>
                  ) : null}
                  {discrepancySummary ? <p className="discrepancy-summary">{discrepancySummary}</p> : null}
                  {discrepancyEvidence.length ? (
                    <div className="component-evidence">
                      {discrepancyEvidence.map((item) => (
                        <a key={item.evidence_id} href={item.permalink || item.source_url} target="_blank" rel="noreferrer">
                          {evidencePresentation(item.source_type).label}: {item.locator || item.file_path || item.evidence_id}
                        </a>
                      ))}
                    </div>
                  ) : null}
                </aside>
              ) : null}
              {protocol.details ? <p>{protocol.details}</p> : null}
              {sameRepresentation ? (
                <RepresentationPipeline
                  title="Observed and predicted representation"
                  value={observed}
                  protocol={protocol}
                  evidenceById={evidenceById}
                />
              ) : (
                <>
                  <RepresentationAsymmetryNote observed={observed} predicted={predicted} />
                  <div className="representation-pair">
                    <RepresentationPipeline title="Observed representation" value={observed} protocol={protocol} evidenceById={evidenceById} />
                    <RepresentationPipeline title="Predicted representation" value={predicted} protocol={protocol} evidenceById={evidenceById} />
                  </div>
                </>
              )}
              {deDefinition ? <StructuredDetails title="Evaluated DE definition" value={deDefinition} /> : null}
              {pipelines.length ? (
                <ReportingPipelinesDetails
                  pipelines={pipelines}
                  evidenceById={evidenceById}
                  protocolEvidenceIds={protocolEvidenceIds}
                />
              ) : null}
              {protocol.code_review_details ? (
                <details className="structured-details"><summary>Code review</summary><p className="structured-details-note">{protocol.code_review_details}</p></details>
              ) : null}
              <section className="linked-evidence" aria-label={`Evidence for ${protocol.metric_reported || protocol.metric_canonical}`}>
                <h5>Linked evidence ({evidence.length})</h5>
                {evidence.map((item) => <EvidenceCard evidence={item} key={item.evidence_id} />)}
              </section>
            </article>
          )
        })}
      </section>
      {contextEvidence.length ? (
        <section className="context-evidence" aria-labelledby="context-evidence-heading">
          <h3 id="context-evidence-heading">Dataset and task evidence ({contextEvidence.length})</h3>
          <p className="section-description">
            Evidence supporting the selected dataset identity and prediction-task context.
          </p>
          {contextEvidence.map((item) => <EvidenceCard evidence={item} key={item.evidence_id} />)}
        </section>
      ) : null}
    </div>
  )
}

function ReportingPipelinesDetails({
  pipelines,
  evidenceById,
  protocolEvidenceIds,
}: {
  pipelines: ReportingPipeline[]
  evidenceById: Map<string, Evidence>
  protocolEvidenceIds: Set<string>
}) {
  return (
    <details className="structured-details reporting-pipelines-details">
      <summary>Score transformation &amp; reporting ({pipelines.length})</summary>
      <div className="reporting-pipelines-list">
        {pipelines.map((pipeline) => {
          const steps = parsedArray(pipeline.steps)
          const extraEvidence = splitIds(pipeline.evidence_ids)
            .filter((id) => !protocolEvidenceIds.has(id))
            .map((id) => evidenceById.get(id))
            .filter(Boolean) as Evidence[]
          return (
            <div className="reporting-pipeline-item" key={pipeline.reporting_pipeline_id}>
              <div className="reporting-pipeline-head">
                <strong>{pipeline.label || formatToken(pipeline.reporting_pipeline_id)}</strong>
                {pipeline.status && pipeline.status !== 'reported' && pipeline.status !== 'encoded' ? (
                  <span className="reporting-pipeline-status">{displayToken(pipeline.status)}</span>
                ) : null}
              </div>
              {steps.length ? (
                <ol className="reporting-pipeline-steps">
                  {steps.map((step, index) => (
                    <li key={`${String(step.step_type ?? step.operation ?? 'step')}-${index}`}>
                      <strong>{displayToken(String(step.step_type ?? step.operation ?? `Step ${index + 1}`))}</strong>
                      <div className="pipeline-fields">
                        {Object.entries(step)
                          .filter(([key, val]) => !['step_type', 'operation', 'evidence'].includes(key) && val !== '' && val !== null && val !== undefined)
                          .map(([key, item]) => (
                            <div className="pipeline-field" key={key}>
                              <span>{displayToken(key)}</span>
                              <span>
                                {key === 'weight_source' && typeof item === 'string'
                                  ? protocolValueLabel('aggregationWeightSource', item)
                                  : key === 'negative_reference' && typeof item === 'string'
                                    ? protocolValueLabel('negativeReference', item)
                                    : displayValue(item, key)}
                              </span>
                            </div>
                          ))}
                      </div>
                    </li>
                  ))}
                </ol>
              ) : pipeline.step_summary ? (
                <p>{pipeline.step_summary}</p>
              ) : null}
              {pipeline.details ? <p>{pipeline.details}</p> : null}
              {extraEvidence.length ? (
                <div className="reporting-pipeline-evidence">
                  {extraEvidence.map((item) => <EvidenceCard evidence={item} key={item.evidence_id} />)}
                </div>
              ) : null}
            </div>
          )
        })}
      </div>
    </details>
  )
}

function StructuredDetails({ title, value }: { title: string; value: JsonObject }) {
  const entries = Object.entries(value).filter(([key, item]) => (
    key !== 'target_class' || (typeof item === 'string' && item.trim() !== '')
  ))
  return (
    <details className="structured-details">
      <summary>{title}</summary>
      <dl className="compact-list">
        {entries.map(([key, item]) => (
          key === 'target_class' ? (
            <div key={key}>
              <dt>Target polarity</dt>
              <dd>{protocolValueLabel('deTargetClass', String(item).trim(), 'expanded')}</dd>
            </div>
          ) : (
            <div key={key}><dt>{formatToken(key)}</dt><dd>{displayValue(item, key)}</dd></div>
          )
        ))}
      </dl>
    </details>
  )
}

function inputStateReference(value: JsonObject | null): string {
  const inputState = (value?.input_state ?? {}) as JsonObject
  const raw = typeof inputState.reference_population === 'string' ? inputState.reference_population.trim() : ''
  return raw || 'none'
}

function inputStateScale(value: JsonObject | null): string {
  const inputState = (value?.input_state ?? {}) as JsonObject
  return typeof inputState.expression_scale === 'string' ? inputState.expression_scale.trim() : ''
}

function RepresentationAsymmetryNote({
  observed,
  predicted,
}: {
  observed: JsonObject | null
  predicted: JsonObject | null
}) {
  if (!observed || !predicted) return null
  const obsRef = inputStateReference(observed)
  const predRef = inputStateReference(predicted)
  if (obsRef === predRef) return null
  const obsScale = inputStateScale(observed)
  const predScale = inputStateScale(predicted)
  const obsDesc = [
    protocolValueLabel('inputReferencePopulation', obsRef, 'expanded').toLowerCase(),
    obsScale ? protocolValueLabel('expressionScale', obsScale, 'expanded').toLowerCase() : '',
  ].filter(Boolean).join(', ')
  const predDesc = [
    protocolValueLabel('inputReferencePopulation', predRef, 'expanded').toLowerCase(),
    predScale ? protocolValueLabel('expressionScale', predScale, 'expanded').toLowerCase() : '',
  ].filter(Boolean).join(', ')
  return (
    <p className="representation-asymmetry-note">
      <strong>Input-reference asymmetry:</strong> observed starts as {obsDesc}; predicted enters {predDesc}.
    </p>
  )
}

function RepresentationPipeline({
  title, value, protocol, evidenceById,
}: {
  title: string
  value: JsonObject | null
  protocol: Protocol
  evidenceById: Map<string, Evidence>
}) {
  if (!value) return null
  const inputState = (value.input_state ?? {}) as JsonObject
  const inputPop = typeof inputState.population === 'string' ? inputState.population.trim() : ''
  const inputSpace = typeof inputState.space === 'string' ? inputState.space.trim() : ''
  const inputScale = inputStateScale(value)
  const inputRef = inputStateReference(value)
  const inputParts = [
    inputPop ? protocolValueLabel('population', inputPop, 'compact') : '',
    inputSpace && inputSpace !== 'not_applicable' && inputSpace !== 'NR' ? protocolValueLabel('space', inputSpace, 'compact') : '',
    inputScale ? protocolValueLabel('expressionScale', inputScale, 'expanded') : '',
  ].filter(Boolean)
  const output = (value.output ?? {}) as JsonObject
  const steps = Array.isArray(value.steps) ? value.steps as JsonObject[] : []
  const completeness = typeof value.pipeline_completeness === 'string' ? value.pipeline_completeness : ''
  const linkedEvidence = (ids: unknown) => (Array.isArray(ids) ? ids : [])
    .map((id) => evidenceById.get(`${protocol.paper}__${String(id)}`) ?? evidenceById.get(String(id)))
    .filter(Boolean) as Evidence[]
  const topEvidence = linkedEvidence(value.evidence)
  return (
    <details className="representation-pipeline">
      <summary>
        {title}: {protocolValueLabel('population', String(output.population ?? 'unknown'))} · {protocolValueLabel('space', String(output.space ?? 'unknown'))}
        {completeness === 'partial' ? ' (partial)' : ''}
      </summary>
      {inputParts.length || inputRef !== 'none' ? (
        <div className="pipeline-input-state">
          <span className="pipeline-input-label">Starting input</span>
          <span>{inputParts.join(' · ')}</span>
          {inputRef !== 'none' ? (
            <span className="pipeline-input-ref-badge">
              {protocolValueLabel('inputReferencePopulation', inputRef, 'expanded')}
            </span>
          ) : null}
        </div>
      ) : null}
      {steps.length ? <ol>{steps.map((step, index) => {
        const support = linkedEvidence(step.evidence)
        return (
          <li key={`${String(step.operation)}-${index}`}>
            <strong>{displayToken(String(step.operation ?? `Step ${index + 1}`))}</strong>
            <div className="pipeline-fields">
              {Object.entries(step).filter(([key]) => !['operation', 'evidence'].includes(key)).map(([key, item]) => (
                <div className="pipeline-field" key={key}>
                  <span>{displayToken(key)}</span><span>{representationFieldValue(key, item)}</span>
                </div>
              ))}
            </div>
            {support.length ? <div className="component-evidence">{support.map((item) => (
              <a key={item.evidence_id} href={item.permalink || item.source_url} target="_blank" rel="noreferrer">{evidencePresentation(item.source_type).label}</a>
            ))}</div> : null}
          </li>
        )
      })}</ol> : !value.details ? (
        <p className="pipeline-note">
          {completeness === 'partial'
            ? 'Only partial transformation details were reported.'
            : 'No intermediate transformation was reported.'}
        </p>
      ) : null}
      {value.details ? <p className="pipeline-note">{representationDetails(value.details)}</p> : null}
      {topEvidence.length ? (
        <div className="component-evidence pipeline-top-evidence">
          {topEvidence.map((item) => (
            <a key={item.evidence_id} href={item.permalink || item.source_url} target="_blank" rel="noreferrer">
              {evidencePresentation(item.source_type).label}: {item.locator || item.file_path}
            </a>
          ))}
        </div>
      ) : null}
    </details>
  )
}

function evidenceHeaderTitle(evidence: Evidence): string {
  if (evidence.source_type === 'code' && evidence.file_path && evidence.locator) {
    return evidence.locator.includes(evidence.file_path)
      ? evidence.locator
      : `${evidence.file_path} · ${evidence.locator}`
  }
  return evidence.locator || evidence.file_path
}

function EvidenceCard({ evidence }: { evidence: Evidence }) {
  const link = evidence.permalink || evidence.source_url
  const source = evidencePresentation(evidence.source_type)
  return (
    <article className={`evidence-card evidence-${source.kind}`}>
      <header><span>{source.label}</span><strong>{evidenceHeaderTitle(evidence)}</strong></header>
      <blockquote>{evidence.excerpt}</blockquote>
      {evidence.interpretation ? <p><strong>Interpretation.</strong> {evidence.interpretation}</p> : null}
      {evidence.source_type === 'code' && evidence.permalink ? (
        <div className="immutable-code-link">
          <a href={evidence.permalink} target="_blank" rel="noreferrer">Immutable code permalink ↗</a>
          {evidence.commit || evidence.file_path ? (
            <code>{[evidence.commit, evidence.file_path].filter(Boolean).join(' · ')}</code>
          ) : null}
        </div>
      ) : link ? <a href={link} target="_blank" rel="noreferrer">Open public evidence ↗</a> : null}
    </article>
  )
}

export function HoverCard({
  hover, protocolsById, evidenceById,
}: {
  hover: Exclude<Hover, null>
  protocolsById: Map<string, Protocol>
  evidenceById: Map<string, Evidence>
}) {
  if (hover.type === 'paper') {
    const paper = hover.paper
    return (
      <div className="hover-card" style={{ left: hover.x, top: hover.y }}>
        <p className="hover-kicker">{ROLE_SINGULAR_LABELS[paper.publication_role]}</p>
        <h3>{paper.title}</h3>
        <p>{paper.authors.slice(0, 6).join(', ')}{paper.authors.length > 6 ? ' et al.' : ''}</p>
        <footer>{paper.date || 'Date unavailable'} · {hover.visibleCount} visible protocols</footer>
      </div>
    )
  }
  if (hover.type === 'band') {
    return (
      <div className="hover-card band-hover-card" style={{ left: hover.x, top: hover.y }}>
        <p className="hover-kicker">{hover.label}</p>
        <h3>{hover.value}</h3>
        <p>{hover.description}</p>
        <footer>{hover.columnCount} visible protocol column{hover.columnCount === 1 ? '' : 's'}</footer>
      </div>
    )
  }
  const protocols = hover.cell.protocolIds.map((id) => protocolsById.get(id)).filter(Boolean) as Protocol[]
  const evidenceIds = new Set(protocols.flatMap((item) => splitIds(item.evidence_ids)))
  const sourceTypes = [...new Set([...evidenceIds]
    .map((id) => evidenceById.get(id)?.source_type)
    .filter(Boolean)
    .map((value) => evidencePresentation(String(value)).label.toLowerCase()))]
  const confidence = [...new Set(protocols.map((item) => item.confidence).filter(Boolean))]
  return (
    <div className="hover-card" style={{ left: hover.x, top: hover.y }}>
      <p className="hover-kicker">{hover.protocol.metricFamily}</p>
      <h3>{protocols[0] ? wideProtocolTitle(protocols[0]) : formatToken(hover.cell.wideProtocolId)}</h3>
      <p>{protocols.length} exact implementation{protocols.length === 1 ? '' : 's'} · {sourceTypes.join(' + ') || 'evidence linked'}</p>
      <footer>{confidence.map((item) => confidenceLabel(item).replace(/^Evidence:\s*/, '')).join(', ') || 'Confidence not recorded'} · click for evidence</footer>
    </div>
  )
}

