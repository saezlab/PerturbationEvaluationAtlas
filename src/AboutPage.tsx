import { useState } from 'react'
import site from '../content/site.json'
import team from '../content/team.json'

const CITATION = 'Schäfer, P. S. L., Reid, K. A., Boldyga, Z., Aksu, E. D., Hakem, H., & Saez-Rodriguez, J. (2026). Towards Principled Evaluation of Single-Cell Perturbation Prediction Models. bioRxiv. https://doi.org/10.64898/2026.07.23.740433'
const BIBTEX = `@article{Schafer_2026_scPertEval,
  author  = {Sch{\\"a}fer, Philipp S. L. and Reid, Kendall A. and Boldyga, Zach and Aksu, Ekin D. and Hakem, Hugo and Saez-Rodriguez, Julio},
  title   = {Towards Principled Evaluation of Single-Cell Perturbation Prediction Models},
  journal = {bioRxiv},
  year    = {2026},
  doi     = {10.64898/2026.07.23.740433}
}`

async function copyText(value: string): Promise<boolean> {
  if (navigator.clipboard?.writeText) {
    try {
      await navigator.clipboard.writeText(value)
      return true
    } catch {
      // Fall through to legacy textarea copy.
    }
  }
  try {
    const textarea = document.createElement('textarea')
    textarea.value = value
    textarea.setAttribute('readonly', '')
    textarea.style.position = 'fixed'
    textarea.style.opacity = '0'
    document.body.appendChild(textarea)
    textarea.select()
    const ok = document.execCommand('copy')
    document.body.removeChild(textarea)
    return ok
  } catch {
    return false
  }
}

function CopyButton({ value, label }: { value: string; label: string }) {
  const [status, setStatus] = useState<'idle' | 'copied' | 'failed'>('idle')
  return (
    <button
      type="button"
      onClick={() => {
        void copyText(value).then((ok) => {
          setStatus(ok ? 'copied' : 'failed')
          window.setTimeout(() => setStatus('idle'), 1500)
        })
      }}
    >
      {status === 'copied' ? 'Copied' : status === 'failed' ? 'Copy failed' : label}
    </button>
  )
}

export function AboutPage() {
  return (
    <div className="about-page page-width">
      <header className="page-hero compact">
        <p className="page-kicker">About</p>
        <h1>Built to make evaluation comparable and discussable</h1>
      </header>
      <section className="about-scope" aria-labelledby="scope">
        <h2 id="scope">Scope</h2>
        <p>The Atlas currently focuses on forward prediction of perturbation responses measured by single-cell RNA sequencing. The Atlas includes comparisons of outcomes derived from those profiles, such as differentially expressed genes and cell-state proportions. Models that exclusively focus on inverse-design are currently excluded.</p>
        <p>For the formal data model—covering entities, controlled vocabularies, matrix metric families, and how curated records map onto matrix columns—explore the <a href="#/framework/ontology">Technical Ontology Explorer</a>.</p>
      </section>
      <section className="citation-panel" id="cite"><div><p className="page-kicker">Cite this work</p><h2>Towards Principled Evaluation of Single-Cell Perturbation Prediction Models</h2><p>{CITATION}</p><div className="button-row"><CopyButton value={CITATION} label="Copy citation" /><CopyButton value={BIBTEX} label="Copy BibTeX" /><a href={site.preprint} target="_blank" rel="noreferrer">Open preprint</a><a href={`${import.meta.env.BASE_URL}CITATION.cff`} download>Download CITATION.cff</a></div></div><pre><code>{BIBTEX}</code></pre></section>
      <section className="team-section" id="team"><div className="section-heading-row"><div><p className="page-kicker">Team</p><h2>Authors</h2></div></div><div className="team-grid">{team.map((person) => <article className="team-card" key={person.name}><h3>{person.name}</h3><p className="affiliations">{person.affiliations.join(' · ')}</p><p>{person.contribution}</p><div className="source-links"><a href={person.orcid} target="_blank" rel="noreferrer">ORCID</a>{person.email ? <a href={`mailto:${person.email}`}>Email</a> : null}</div></article>)}</div></section>
    </div>
  )
}
