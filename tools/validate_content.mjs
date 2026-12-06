import { existsSync, readFileSync, readdirSync } from 'node:fs'
import { basename, join } from 'node:path'

const root = new URL('..', import.meta.url)
const readJson = (path) => JSON.parse(readFileSync(new URL(path, root), 'utf8'))
const fail = (message) => errors.push(message)
const errors = []

const ontology = readJson('content/ontology.json')
const ontologyReference = readJson('content/ontology_reference.json')
const references = readJson('content/references.json')
const software = readJson('content/software.json')
const chartIds = new Set(readJson('content/charts.json'))
const release = readJson('content/release.json')
const packageMetadata = readJson('package.json')
const papers = readJson('public/data/papers.json')
const protocols = readJson('public/data/protocols.json')
const pagesDir = new URL('content/pages/', root)
const pageFiles = readdirSync(pagesDir).filter((name) => name.endsWith('.md'))
const pageSlugs = new Set(pageFiles.map((name) => basename(name, '.md')))
const nodeIds = new Set()
const nodePages = new Set()
const draftPageSlugs = new Set()

if (!/^(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)$/.test(release.version ?? '')) {
  fail(`Atlas release version must use MAJOR.MINOR.PATCH: ${release.version ?? 'missing'}`)
}
if (!['preview', 'stable'].includes(release.status)) {
  fail(`Atlas release status must be preview or stable: ${release.status ?? 'missing'}`)
}
if (packageMetadata.version !== release.version) {
  fail(`package.json version ${packageMetadata.version} does not match Atlas release ${release.version}`)
}

for (const node of ontology.nodes ?? []) {
  if (!node.id || !node.title || !node.category || !node.summary || !node.page) {
    fail(`Ontology node is missing a required field: ${JSON.stringify(node)}`)
  }
  if (nodeIds.has(node.id)) fail(`Duplicate ontology node id: ${node.id}`)
  if (nodePages.has(node.page)) fail(`Duplicate ontology page: ${node.page}`)
  nodeIds.add(node.id)
  nodePages.add(node.page)
  if (node.draft) draftPageSlugs.add(node.page)
  if (!pageSlugs.has(node.page)) fail(`Ontology page does not exist: content/pages/${node.page}.md`)
}
for (const node of ontology.nodes ?? []) {
  if (node.parent && !nodeIds.has(node.parent)) fail(`Unknown parent '${node.parent}' for ontology node '${node.id}'`)
}

const standalonePageSlugs = ['home', 'guiding-criteria', 'evaluation-diversity']
const expectedPageSlugs = new Set([...standalonePageSlugs, ...nodePages])
for (const slug of expectedPageSlugs) {
  if (!pageSlugs.has(slug)) fail(`Required Markdown page does not exist: content/pages/${slug}.md`)
}
for (const slug of pageSlugs) {
  if (!expectedPageSlugs.has(slug)) fail(`Markdown page is not registered as a standalone page or an ontology topic: content/pages/${slug}.md`)
}

const referenceKeys = new Set()
for (const reference of references) {
  if (!reference.citekey || !reference.title || !reference.url) fail(`Reference is missing a required field: ${JSON.stringify(reference)}`)
  if (referenceKeys.has(reference.citekey)) fail(`Duplicate reference citekey: ${reference.citekey}`)
  referenceKeys.add(reference.citekey)
}

for (const filename of pageFiles) {
  const markdown = readFileSync(join(pagesDir.pathname, filename), 'utf8')
  if (!markdown.startsWith('# ')) fail(`${filename}: page must start with a level-one heading`)
  if (!draftPageSlugs.has(basename(filename, '.md')) && markdown.trim().length < 300) fail(`${filename}: page is too short to be substantive`)
  for (const group of markdown.matchAll(/\[((?:@[A-Za-z0-9_:.-]+)(?:;\s*@[A-Za-z0-9_:.-]+)*)\]/g)) {
    for (const match of group[1].matchAll(/@([A-Za-z0-9_:.-]+)/g)) {
      if (!referenceKeys.has(match[1])) fail(`${filename}: unknown citekey @${match[1]}`)
    }
  }
  for (const match of markdown.matchAll(/\]\(#\/framework\/([A-Za-z0-9_-]+)\)/g)) {
    if (!nodePages.has(match[1])) fail(`${filename}: unknown framework link #/framework/${match[1]}`)
  }
  for (const match of markdown.matchAll(/^```chart\n([^\n]*)\n```$/gm)) {
    if (!chartIds.has(match[1].trim())) fail(`${filename}: unknown chart '${match[1].trim()}' (see content/charts.json)`)
  }
  for (const match of markdown.matchAll(/!\[[^\]]*\]\((\/assets\/[^)]+)\)/g)) {
    if (!existsSync(new URL(`public${match[1]}`, root))) fail(`${filename}: missing public asset ${match[1]}`)
  }
}

const expectedSoftware = [
  'scPertEval', 'cell-eval', 'cell-eval2', 'GGE', 'pertpy', 'PertEval',
  'PerturBench', 'Systema', 'scArchon', 'CellSimBench',
]
if (JSON.stringify(software.map((item) => item.name)) !== JSON.stringify(expectedSoftware)) {
  fail(`Software registry must contain the agreed ten entries in order: ${expectedSoftware.join(', ')}`)
}
for (const item of software) {
  if (!item.name || !item.category || !item.summary || !item.repository || !item.status) fail(`Software entry is incomplete: ${item.name ?? JSON.stringify(item)}`)
  if (!/^https:\/\/github\.com\//.test(item.repository)) fail(`Software repository is not a GitHub URL: ${item.name}`)
  if (item.documentation && !/^https:\/\//.test(item.documentation)) fail(`Software documentation URL is invalid: ${item.name}`)
  if (item.paper_url && !/^https:\/\//.test(item.paper_url)) fail(`Software paper URL is invalid: ${item.name}`)
  if ((item.citekey && !item.paper_url) || (!item.citekey && item.paper_url)) {
    fail(`Software paper metadata must provide both citekey and paper_url when present: ${item.name}`)
  }
  if (item.atlas_paper_id) {
    const paper = papers.find((candidate) => candidate.paper === item.atlas_paper_id)
    if (!paper) fail(`Software Atlas paper does not exist: ${item.name} -> ${item.atlas_paper_id}`)
    else if (paper.citekey !== item.citekey) fail(`Software citekey does not match its Atlas paper: ${item.name}`)
  }
}

const rootCitation = readFileSync(new URL('CITATION.cff', root), 'utf8')
const publicCitation = readFileSync(new URL('public/CITATION.cff', root), 'utf8')
if (rootCitation !== publicCitation) fail('CITATION.cff and public/CITATION.cff differ')

const protocolIds = new Set(protocols.map((item) => item.protocol_id))
if (!Array.isArray(ontologyReference.entities) || !ontologyReference.entities.length) {
  fail('content/ontology_reference.json must define a non-empty entities array')
}
if (!ontologyReference.vocabularies || typeof ontologyReference.vocabularies !== 'object') {
  fail('content/ontology_reference.json must define a vocabularies object')
}
const vocabIds = new Set(Object.keys(ontologyReference.vocabularies ?? {}))
for (const entity of ontologyReference.entities ?? []) {
  for (const field of entity.fields ?? []) {
    if (field.vocabulary_id && !vocabIds.has(field.vocabulary_id)) {
      fail(`content/ontology_reference.json entity '${entity.id}' field '${field.name}' links to unknown vocabulary '${field.vocabulary_id}'`)
    }
  }
}
for (const band of ontologyReference.matrix_bands ?? []) {
  if (band.vocabulary_id && !vocabIds.has(band.vocabulary_id)) {
    fail(`content/ontology_reference.json matrix band '${band.key}' links to unknown vocabulary '${band.vocabulary_id}'`)
  }
}
for (const [vocabId, vocab] of Object.entries({
  ...(ontologyReference.vocabularies ?? {}),
  ...(ontologyReference.display_vocabularies ?? {}),
})) {
  if (vocab.framework_page && !nodePages.has(vocab.framework_page)) {
    fail(`content/ontology_reference.json vocabulary '${vocabId}' links to unknown framework page '${vocab.framework_page}'`)
  }
  for (const [termKey, term] of Object.entries(vocab.terms ?? {})) {
    if (term.framework_page && !nodePages.has(term.framework_page)) {
      fail(`content/ontology_reference.json term '${vocabId}.${termKey}' links to unknown framework page '${term.framework_page}'`)
    }
  }
}
for (const band of ontologyReference.matrix_bands ?? []) {
  if (band.framework_page && !nodePages.has(band.framework_page)) {
    fail(`content/ontology_reference.json matrix band '${band.key}' links to unknown framework page '${band.framework_page}'`)
  }
}
for (const [metricId, slug] of Object.entries(ontologyReference.framework_metric_links ?? {})) {
  if (!nodePages.has(slug)) {
    fail(`content/ontology_reference.json framework_metric_links['${metricId}'] points to unknown framework page '${slug}'`)
  }
}
for (const example of ontologyReference.examples ?? []) {
  if (!protocolIds.has(example.protocol_id)) {
    fail(`content/ontology_reference.json example '${example.id}' references unknown protocol_id '${example.protocol_id}'`)
  }
}

if (errors.length) {
  console.error(`Content validation failed with ${errors.length} error${errors.length === 1 ? '' : 's'}:`)
  for (const error of errors) console.error(`- ${error}`)
  process.exit(1)
}

console.log(`Content validation passed: ${ontology.nodes.length} ontology topics, ${pageFiles.length} Markdown pages, ${references.length} references, ${software.length} software entries.`)
