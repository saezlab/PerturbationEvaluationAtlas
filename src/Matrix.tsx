import { memo, useEffect, useRef, type CSSProperties, type MouseEvent } from 'react'
import {
  bandValueDescription, bandValueExpandedLabel, bandValueLabel, cellKey, MATRIX_BAND_ORDER,
  matrixPaperLabel, visiblePublicationRole, wideProtocolDisplayTitle, type MatrixBandKey,
} from './model'
import { bandValueTone, colorFor } from './palette'
import type { MatrixCell, Paper, WideProtocol } from './types'
import type { Hover, Selection } from './ui-types'

const BAND_CONFIG: Record<MatrixBandKey, {
  label: string
  colorKey: string
  description: string
}> = {
  population: {
    label: 'Representation', colorKey: 'population',
    description: 'Population-level object presented to the metric.',
  },
  space: {
    label: 'Feature space', colorKey: 'space',
    description: 'Coordinate or embedding space in which comparison occurs.',
  },
  referencePopulation: {
    label: 'Reference population', colorKey: 'referencePopulation',
    description: 'Population or background used to define the evaluated response.',
  },
  featureSet: {
    label: 'Feature set', colorKey: 'featureSet',
    description: 'Gene or feature subset on which the metric is evaluated.',
  },
  size: {
    label: 'Feature number', colorKey: 'size',
    description: 'Readable range for the selected feature count.',
  },
  targetPolicy: {
    label: 'Target-gene policy', colorKey: 'targetPolicy',
    description: 'How perturbation targets enter the final comparison-feature panel.',
  },
  weighting: {
    label: 'Feature weighting', colorKey: 'weighting',
    description: 'Whether features are unweighted or receive unequal weights.',
  },
  metric: {
    label: 'Metric', colorKey: 'metricGroup',
    description: 'Readable metric identity used for the matrix column.',
  },
  deObject: {
    label: 'DE object', colorKey: 'deObject',
    description: 'Differential-expression result evaluated by a DE protocol; not applicable otherwise.',
  },
}

function runs(protocols: WideProtocol[], field: keyof WideProtocol) {
  const result: Array<{ value: string; length: number; metricFamily: string }> = []
  for (const protocol of protocols) {
    const value = String(protocol[field])
    const previous = result.at(-1)
    if (previous?.value === value) previous.length += 1
    else result.push({ value, length: 1, metricFamily: protocol.metricFamily })
  }
  return result
}

function point(event: MouseEvent) {
  return {
    x: Math.max(8, Math.min(event.clientX + 14, window.innerWidth - 370)),
    y: Math.max(8, Math.min(event.clientY + 14, window.innerHeight - 240)),
  }
}

const ROW_HEIGHT = 23
const PROTOCOL_COL_WIDTH = 20

export const Matrix = memo(function Matrix({
  papers,
  protocols,
  cells,
  visibleCountByPaper,
  onHover,
  onSelect,
  bandOrder = MATRIX_BAND_ORDER,
  emptyTitle = 'No classified protocols match this view',
  emptyMessage = 'Try another role, reporting tier, year range, or protocol filter.',
}: {
  papers: Paper[]
  protocols: WideProtocol[]
  cells: Map<string, MatrixCell>
  visibleCountByPaper: Map<string, number>
  onHover: (value: Hover) => void
  onSelect: (value: Selection) => void
  bandOrder?: readonly MatrixBandKey[]
  emptyTitle?: string
  emptyMessage?: string
}) {
  const headerPaneRef = useRef<HTMLDivElement>(null)
  const headerScrollRef = useRef<HTMLDivElement>(null)
  const papersScrollRef = useRef<HTMLDivElement>(null)
  const bodyScrollRef = useRef<HTMLDivElement>(null)
  const hSyncSourceRef = useRef<'header' | 'body' | null>(null)
  const vSyncSourceRef = useRef<'papers' | 'body' | null>(null)
  const hoveringRef = useRef(false)

  useEffect(() => {
    const headerScroll = headerScrollRef.current
    const papersScroll = papersScrollRef.current
    const bodyScroll = bodyScrollRef.current
    if (!headerScroll || !papersScroll || !bodyScroll) return

    const syncScrollbarGutters = () => {
      const vScrollbarWidth = Math.max(0, bodyScroll.offsetWidth - bodyScroll.clientWidth)
      headerScroll.style.marginRight = vScrollbarWidth ? `${vScrollbarWidth}px` : ''
      const hScrollbarHeight = Math.max(0, bodyScroll.offsetHeight - bodyScroll.clientHeight)
      papersScroll.style.marginBottom = hScrollbarHeight ? `${hScrollbarHeight}px` : ''
      if (headerScroll.scrollLeft !== bodyScroll.scrollLeft) {
        headerScroll.scrollLeft = bodyScroll.scrollLeft
      }
      if (papersScroll.scrollTop !== bodyScroll.scrollTop) {
        papersScroll.scrollTop = bodyScroll.scrollTop
      }
    }

    syncScrollbarGutters()
    if (typeof ResizeObserver === 'undefined') return
    const observer = new ResizeObserver(syncScrollbarGutters)
    observer.observe(bodyScroll)
    return () => observer.disconnect()
  }, [papers.length, protocols.length])

  useEffect(() => {
    const headerPane = headerPaneRef.current
    const papersScroll = papersScrollRef.current
    const bodyScroll = bodyScrollRef.current
    if (!headerPane || !papersScroll || !bodyScroll) return

    const handleHeaderWheel = (event: WheelEvent) => {
      if (event.deltaY === 0 && event.deltaX === 0) return
      const scaleY = event.deltaMode === 1 ? ROW_HEIGHT : event.deltaMode === 2 ? bodyScroll.clientHeight : 1
      const scaleX = event.deltaMode === 1 ? PROTOCOL_COL_WIDTH : event.deltaMode === 2 ? bodyScroll.clientWidth : 1
      const deltaY = event.deltaY * scaleY
      const deltaX = event.deltaX * scaleX
      if (deltaY !== 0) {
        bodyScroll.scrollTop += deltaY
        if (deltaX !== 0) bodyScroll.scrollLeft += deltaX
        event.preventDefault()
      } else if (!headerScrollRef.current?.contains(event.target as Node) && deltaX !== 0) {
        bodyScroll.scrollLeft += deltaX
        event.preventDefault()
      }
    }

    const handlePapersWheel = (event: WheelEvent) => {
      if (event.deltaX === 0) return
      const scaleX = event.deltaMode === 1 ? PROTOCOL_COL_WIDTH : event.deltaMode === 2 ? bodyScroll.clientWidth : 1
      const scaleY = event.deltaMode === 1 ? ROW_HEIGHT : event.deltaMode === 2 ? bodyScroll.clientHeight : 1
      bodyScroll.scrollLeft += event.deltaX * scaleX
      if (event.deltaY !== 0) {
        bodyScroll.scrollTop += event.deltaY * scaleY
      }
      event.preventDefault()
    }

    headerPane.addEventListener('wheel', handleHeaderWheel, { passive: false })
    papersScroll.addEventListener('wheel', handlePapersWheel, { passive: false })
    return () => {
      headerPane.removeEventListener('wheel', handleHeaderWheel)
      papersScroll.removeEventListener('wheel', handlePapersWheel)
    }
  }, [papers.length, protocols.length])

  if (!papers.length || !protocols.length) {
    return (
      <div className="empty-state">
        <h3>{emptyTitle}</h3>
        <p>{emptyMessage}</p>
      </div>
    )
  }

  const bandFields = bandOrder.map((key) => ({ key, ...BAND_CONFIG[key] }))
  const protocolsWidth = protocols.length * PROTOCOL_COL_WIDTH

  const reportHover = (value: Hover) => {
    hoveringRef.current = value !== null
    onHover(value)
  }

  const clearHoverOnScroll = () => {
    if (hoveringRef.current) {
      hoveringRef.current = false
      onHover(null)
    }
  }

  const handleBodyScroll = () => {
    clearHoverOnScroll()
    const bodyScroll = bodyScrollRef.current
    const headerScroll = headerScrollRef.current
    const papersScroll = papersScrollRef.current
    if (!bodyScroll) return

    if (hSyncSourceRef.current === 'header') {
      hSyncSourceRef.current = null
    } else if (headerScroll && headerScroll.scrollLeft !== bodyScroll.scrollLeft) {
      const prev = headerScroll.scrollLeft
      hSyncSourceRef.current = 'body'
      headerScroll.scrollLeft = bodyScroll.scrollLeft
      if (headerScroll.scrollLeft === prev) hSyncSourceRef.current = null
    }

    if (vSyncSourceRef.current === 'papers') {
      vSyncSourceRef.current = null
    } else if (papersScroll && papersScroll.scrollTop !== bodyScroll.scrollTop) {
      const prev = papersScroll.scrollTop
      vSyncSourceRef.current = 'body'
      papersScroll.scrollTop = bodyScroll.scrollTop
      if (papersScroll.scrollTop === prev) vSyncSourceRef.current = null
    }
  }

  const handleHeaderScroll = () => {
    clearHoverOnScroll()
    const bodyScroll = bodyScrollRef.current
    const headerScroll = headerScrollRef.current
    if (!bodyScroll || !headerScroll) return
    if (hSyncSourceRef.current === 'body') {
      hSyncSourceRef.current = null
      return
    }
    if (bodyScroll.scrollLeft !== headerScroll.scrollLeft) {
      const prev = bodyScroll.scrollLeft
      hSyncSourceRef.current = 'header'
      bodyScroll.scrollLeft = headerScroll.scrollLeft
      if (bodyScroll.scrollLeft === prev) hSyncSourceRef.current = null
    }
  }

  const handlePapersScroll = () => {
    clearHoverOnScroll()
    const bodyScroll = bodyScrollRef.current
    const papersScroll = papersScrollRef.current
    if (!bodyScroll || !papersScroll) return
    if (vSyncSourceRef.current === 'body') {
      vSyncSourceRef.current = null
      return
    }
    if (bodyScroll.scrollTop !== papersScroll.scrollTop) {
      const prev = bodyScroll.scrollTop
      vSyncSourceRef.current = 'papers'
      bodyScroll.scrollTop = papersScroll.scrollTop
      if (bodyScroll.scrollTop === prev) vSyncSourceRef.current = null
    }
  }

  return (
    <div className="matrix-shell">
      <div className="matrix-header-pane" ref={headerPaneRef}>
        <div className="matrix-header-corner">
          {bandFields.map((band, bandIndex) => {
            const isBottomRow = bandIndex === bandFields.length - 1
            return (
              <div
                key={band.key}
                className={isBottomRow ? 'band-name header-bottom-cell' : 'band-name'}
              >
                {band.label}
              </div>
            )
          })}
        </div>
        <div
          className="matrix-header-scroll"
          ref={headerScrollRef}
          onScroll={handleHeaderScroll}
        >
          <div
            className="matrix-header-grid"
            role="region"
            aria-label="Evaluation protocol bands"
            style={{ width: protocolsWidth }}
          >
            {bandFields.map((band, bandIndex) => {
              const isBottomRow = bandIndex === bandFields.length - 1
              return (
                <div key={band.key} className={isBottomRow ? 'matrix-header-row header-bottom-row' : 'matrix-header-row'}>
                  {runs(protocols, band.key).map((run, index) => {
                    const tone = bandValueTone(run.value)
                    const useColor = tone === 'normal'
                    const accentColor = band.key === 'metric'
                      ? colorFor('metricGroup', run.metricFamily)
                      : colorFor(band.colorKey, run.value)
                    const displayValue = bandValueLabel(band.key, run.value)
                    const expandedValue = bandValueExpandedLabel(band.key, run.value)
                    const minimum = Math.max(2, Math.ceil(displayValue.length / 3.2))
                    const spanWidth = run.length * PROTOCOL_COL_WIDTH
                    const classNames = [
                      'band-cell',
                      band.key === 'metric' ? 'major-band' : '',
                      isBottomRow ? 'header-bottom-cell' : '',
                      tone === 'recessed' ? 'band-cell--recessed' : '',
                      tone === 'unspecified' ? 'band-cell--unspecified' : '',
                      useColor ? 'band-cell--colored' : '',
                    ].filter(Boolean).join(' ')
                    const cellStyle: CSSProperties = useColor
                      ? ({ width: spanWidth, flexBasis: spanWidth, '--band-accent': accentColor } as CSSProperties)
                      : { width: spanWidth, flexBasis: spanWidth }
                    return (
                      <div
                        key={`${run.value}-${index}`}
                        className={classNames}
                        style={cellStyle}
                        title={expandedValue}
                        aria-label={`${band.label}: ${expandedValue}`}
                        onMouseMove={(event) => reportHover({
                          type: 'band', label: band.label, value: expandedValue,
                          description: bandValueDescription(band.key, run.value) || band.description,
                          columnCount: run.length, ...point(event),
                        })}
                        onMouseLeave={() => reportHover(null)}
                      >
                        {run.length >= minimum ? <span className="band-cell-label">{displayValue}</span> : null}
                      </div>
                    )
                  })}
                </div>
              )
            })}
          </div>
        </div>
      </div>

      <div className="matrix-body-pane">
        <div
          className="matrix-papers-scroll"
          ref={papersScrollRef}
          onScroll={handlePapersScroll}
        >
          <div
            className="matrix-papers-list"
            role="region"
            aria-label="Sources and benchmarks"
          >
            {papers.map((paper, paperIndex) => {
              const roleChanged = paperIndex === 0
                || visiblePublicationRole(papers[paperIndex - 1].publication_role) !== visiblePublicationRole(paper.publication_role)
              return (
                <div
                  key={paper.paper}
                  className={roleChanged ? 'paper-cell role-start' : 'paper-cell'}
                >
                  <button
                    type="button"
                    onMouseMove={(event) => reportHover({
                      type: 'paper', paper, ...point(event),
                      visibleCount: visibleCountByPaper.get(paper.paper) ?? 0,
                    })}
                    onMouseLeave={() => reportHover(null)}
                    onClick={() => onSelect({ type: 'paper', paperId: paper.paper })}
                  >
                    {matrixPaperLabel(paper)}
                  </button>
                </div>
              )
            })}
          </div>
        </div>

        <div
          className="matrix-body-scroll"
          ref={bodyScrollRef}
          onScroll={handleBodyScroll}
        >
          <table
            className="matrix-table matrix-body-table"
            aria-label="Sources and reported evaluation protocols"
            style={{ width: protocolsWidth } as CSSProperties}
          >
            <colgroup>
              {protocols.map((protocol) => <col key={protocol.id} style={{ width: PROTOCOL_COL_WIDTH }} />)}
            </colgroup>
            <tbody>
              {papers.map((paper, paperIndex) => {
                const roleChanged = paperIndex === 0
                  || visiblePublicationRole(papers[paperIndex - 1].publication_role) !== visiblePublicationRole(paper.publication_role)
                return (
                  <tr key={paper.paper} className={roleChanged ? 'role-start' : ''}>
                    {protocols.map((protocol) => {
                      const cell = cells.get(cellKey(paper.paper, protocol.id))
                      return (
                        <td key={protocol.id} className={cell ? 'filled' : ''}>
                          {cell ? (
                            <button
                              type="button"
                              aria-label={`${paper.title}: ${wideProtocolDisplayTitle(protocol)}`}
                              onMouseMove={(event) => reportHover({ type: 'cell', cell, protocol, ...point(event) })}
                              onMouseLeave={() => reportHover(null)}
                              onClick={() => onSelect({ type: 'cell', cell })}
                            />
                          ) : null}
                        </td>
                      )
                    })}
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
})

