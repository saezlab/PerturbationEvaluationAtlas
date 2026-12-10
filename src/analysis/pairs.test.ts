import { readFileSync } from 'node:fs'
import { describe, expect, it } from 'vitest'
import chartIds from '../../content/charts.json'
import { chartBlockId } from '../markdownCharts'
import { choiceOptions, compare, defaultPair, neighbours, snap, type Side } from './pairs'
import type { EvaluationDiversity, Explorer, ExplorerTask } from './types'

const root = new URL('../../public/data/analyses/evaluation-diversity/', import.meta.url)
const explorer = JSON.parse(readFileSync(new URL('protocol-explorer.json', root), 'utf8')) as Explorer
const summaries = JSON.parse(readFileSync(new URL('evaluation-diversity.json', root), 'utf8')) as EvaluationDiversity
const choiceKeys = explorer.choices.map((choice) => choice.key)
const mean = (protocol: number): Side => ({ protocol, aggregation: 'mean' })

function task(id: string): ExplorerTask {
  const found = explorer.tasks.find((item) => item.id === id)
  if (!found) throw new Error(`missing task ${id}`)
  return found
}

function protocolIndex(item: ExplorerTask, id: string): number {
  const index = item.protocols.findIndex((protocol) => protocol.id === id)
  if (index === -1) throw new Error(`missing protocol ${id}`)
  return index
}

function winners(item: ExplorerTask, indices: number[]): string[] {
  return indices.map((index) => item.models[index]).sort()
}

describe('protocol explorer snapshot', () => {
  it('reproduces the published winner disagreement of every task from the explorer data alone', () => {
    for (const summary of summaries.ranking.tasks) {
      const item = task(summary.id)
      let pairs = 0
      let disagreements = 0
      for (let a = 0; a < item.protocols.length; a += 1) {
        for (let b = a + 1; b < item.protocols.length; b += 1) {
          pairs += 1
          if (compare(item, mean(a), mean(b)).winnerChanged) disagreements += 1
        }
      }
      expect([summary.id, pairs, disagreements]).toEqual([summary.id, summary.protocol_pairs, summary.disagreeing_pairs])
    }
  })

  it('reproduces the per-choice winner-change counts of the matched pairs', () => {
    for (const item of explorer.tasks) {
      const counts = new Map<string, [number, number]>()
      for (const [a, b, choice] of item.matched_pairs) {
        const [n, k] = counts.get(choice) ?? [0, 0]
        counts.set(choice, [n + 1, k + (compare(item, mean(a), mean(b)).winnerChanged ? 1 : 0)])
      }
      const aggregation = item.protocols.map((_, index) => compare(item, mean(index), { protocol: index, aggregation: 'median' }).winnerChanged)
      counts.set('aggregation', [aggregation.length, aggregation.filter(Boolean).length])
      for (const row of summaries.ranking.factors.filter((factor) => factor.task === item.id)) {
        expect([item.id, row.choice, ...(counts.get(row.choice) ?? [0, 0])]).toEqual([item.id, row.choice, row.matched_pairs, row.winner_changes])
      }
    }
  })

  it('shows the curated manuscript examples with their winners', () => {
    const examples: [string, string, string, Side['aggregation'], string, string][] = [
      ['essential_perturbation_generalization', 'atlas-82fa0e6eeea5', 'atlas-a59ef7a63008', 'mean', 'tabicl', 'scgpt'],
      ['genetic_context_transfer', 'atlas-c71f67d8c406', 'atlas-aba5a0c5e9da', 'mean', 'linear', 'txpert-xcell-gat'],
      ['chemical_context_transfer', 'atlas-a742ad649071', 'atlas-91bc534a0bfd', 'mean', 'linear', 'sams-vae-s'],
      ['chemical_context_transfer', 'atlas-a73f96af6466', 'atlas-a73f96af6466', 'median', 'sams-vae-s', 'no-change'],
    ]
    for (const [taskId, first, second, aggregation, winnerA, winnerB] of examples) {
      const item = task(taskId)
      const result = compare(item, mean(protocolIndex(item, first)), { protocol: protocolIndex(item, second), aggregation })
      expect([winners(item, result.first.winners), winners(item, result.second.winners)]).toEqual([[winnerA], [winnerB]])
      expect(result.kind).toBe(aggregation === 'median' ? 'aggregation' : 'matched')
    }
  })

  it('labels pairs that the analysis did not compare', () => {
    const item = explorer.tasks[0]
    expect(compare(item, mean(0), { protocol: 1, aggregation: 'median' }).kind).toBe('unanalyzed')
    expect(compare(item, mean(0), mean(0)).kind).toBe('same')
  })
})

describe('choosing protocols by evaluation choice', () => {
  const item = explorer.tasks[0]

  it('describes every protocol uniquely', () => {
    const described = item.protocols.map((protocol) => choiceKeys.map((key) => protocol.choices[key]).join('|'))
    expect(new Set(described).size).toBe(described.length)
  })

  it('snaps to the protocol with the new value that changes the fewest other choices', () => {
    for (let current = 0; current < item.protocols.length; current += 7) {
      for (const choice of choiceKeys) {
        for (const option of choiceOptions(item, choiceKeys, current, choice)) {
          const next = item.protocols[snap(item, choiceKeys, current, choice, option.value)]
          expect(next.choices[choice]).toBe(option.value)
          const others = choiceKeys.filter((key) => key !== choice && next.choices[key] !== item.protocols[current].choices[key])
          expect(others.length === 0).toBe(option.keepsOthers)
        }
      }
    }
  })

  it('finds matched neighbours symmetrically and opens on a pair whose winner changes', () => {
    for (let protocol = 0; protocol < item.protocols.length; protocol += 1) {
      for (const neighbour of neighbours(item, choiceKeys, protocol)) {
        expect(neighbours(item, choiceKeys, neighbour.protocol).some((back) => back.protocol === protocol)).toBe(true)
        expect(neighbour.changes.length).toBeGreaterThan(0)
      }
    }
    for (const each of explorer.tasks) {
      const [a, b] = defaultPair(each, choiceKeys)
      expect(compare(each, a, b).winnerChanged).toBe(true)
    }
  })
})

describe('chart blocks', () => {
  it('reads the chart id of a fenced chart block only', () => {
    const block = (language: string, text: string) => ({ tagName: 'pre', children: [{ tagName: 'code', properties: { className: [`language-${language}`] }, children: [{ value: `${text}\n` }] }] })
    expect(chartBlockId(block('chart', 'census-cumulative'))).toBe('census-cumulative')
    expect(chartBlockId(block('python', 'print(1)'))).toBeNull()
  })

  it('places every chart in the page and registers every chart the page renders', async () => {
    const { CHARTS } = await import('./EvaluationDiversityPage')
    const page = readFileSync(new URL('../../content/pages/evaluation-diversity.md', import.meta.url), 'utf8')
    const placed = [...page.matchAll(/^```chart\n([^\n]+)\n```$/gm)].map((match) => match[1].trim())
    expect(Object.keys(CHARTS).sort()).toEqual([...chartIds].sort())
    expect([...placed].sort()).toEqual([...chartIds].sort())
  })
})
