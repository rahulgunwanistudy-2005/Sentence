import { useEffect, useState } from 'react'
import { appError, read } from './api'
import type { Interval, Report } from './api'

const modes = [
  ['swiss_keywords', 'Swiss keyword search'],
  ['local', 'SignalKept local'],
  ['model_only', 'Gemini only'],
  ['full', 'SignalKept with Gemini'],
] as const

const names: Record<string, string> = {
  en: 'English', de: 'German', es: 'Spanish', fr: 'French', ja: 'Japanese',
  purchase: 'Purchase', transfer: 'Transfer', sign_in: 'Sign-in',
  credential: 'Credential change', sim: 'SIM change', delivery: 'Delivery',
}
const percent = (number: number) => `${Math.round(number * 100)}%`
const interval = (value: Interval) => value.ci95
  ? `${percent(value.ci95[0])} to ${percent(value.ci95[1])}` : 'Unavailable'

function Breakdown({ title, values }: { title: string; values?: Record<string, Interval> }) {
  if (!values) return null
  return (
    <details className="breakdown">
      <summary>{title}</summary>
      <dl className="results-list">
        {Object.entries(values).map(([key, value]) => (
          <div key={key}>
            <dt>{names[key] || key}</dt>
            <dd>{value.found} of {value.total} <small>({interval(value)})</small></dd>
          </div>
        ))}
      </dl>
    </details>
  )
}

export default function Evidence() {
  const [report, setReport] = useState<Report | null>(null)
  const [misses, setMisses] = useState('')
  const [error, setError] = useState('')

  useEffect(() => {
    const controller = new AbortController()
    void read<Report>('/api/evaluation', { signal: controller.signal }).then(setReport).catch((failure) => {
      if (!controller.signal.aborted) setError(appError(failure))
    })
    void fetch('/api/evaluation/misses', { signal: controller.signal }).then((response) => (
      response.ok ? response.text() : ''
    )).then(setMisses).catch(() => {})
    return () => controller.abort()
  }, [])

  const local = report?.modes.local
  return (
    <section className="detail-panel evidence" aria-labelledby="proof-title" data-demo="evaluation">
      <h1 id="proof-title">How well it works</h1>
      <p>We compare the reader with the Swiss NCSC’s advice to search for
        “password,” “payment,” “order,” or “security.”</p>
      {error && <p role="alert" className="form-error">{error}</p>}
      {!report && !error && <p role="status">Loading measured results…</p>}
      {report && (
        <>
          <p className="sample">Synthetic {report.split === 'dev' ? 'development' : report.split} set.
            {' '}{report.floods.toLocaleString()} floods and {report.messages.toLocaleString()} emails.</p>
          <div className="table-scroll" tabIndex={0} role="region" aria-label="Benchmark comparison">
            <table>
              <caption>Alerts surfaced, with 95% confidence intervals</caption>
              <thead><tr><th scope="col">Method</th><th scope="col">Buried alerts</th>
                <th scope="col">95% interval</th>
              </tr></thead>
              <tbody>{modes.map(([key, name]) => {
                const mode = report.modes[key]
                return (
                  <tr key={key}>
                    <th scope="row">{name}</th>
                    {mode?.alerts ?
                      <>
                        <td>{mode.alerts.found} of {mode.alerts.total}</td>
                        <td>{interval(mode.alerts)}</td>
                      </> : <td colSpan={2}>Awaiting model evaluation</td>}
                  </tr>
                )
              })}</tbody>
            </table>
          </div>
          <p className="muted">Counting an alert includes anything surfaced for manual review.
            The benchmark uses fictional mail. It does not estimate accuracy on your inbox.</p>
          <details className="breakdown">
            <summary>Messages kept and empty floods</summary>
            <div className="table-scroll" tabIndex={0} role="region" aria-label="Review workload">
              <table>
                <caption>Review workload and empty flood outcomes</caption>
                <thead><tr><th scope="col">Method</th><th scope="col">Harmless per flood</th>
                  <th scope="col">Empty floods found</th></tr></thead>
                <tbody>{modes.map(([key, name]) => {
                  const mode = report.modes[key]
                  return mode?.alerts && (
                    <tr key={key}><th scope="row">{name}</th>
                      <td>{mode.harmless_kept_per_flood?.mean?.toFixed(1) ?? 'Unavailable'}</td>
                      <td>{mode.nothing_hidden
                        ? `${mode.nothing_hidden.found} of ${mode.nothing_hidden.total}` : 'Unavailable'}</td>
                    </tr>
                  )
                })}</tbody>
              </table>
            </div>
          </details>
          <Breakdown title="Local results by language" values={local?.by_language} />
          <Breakdown title="Local results by alert type" values={local?.by_type} />
          {misses && <details className="breakdown"><summary>Every benchmark miss</summary>
            <pre className="misses">{misses}</pre></details>}
        </>
      )}
      <h2>Other ways to look</h2>
      <p>UtilForge builds searches from a description or sorts pasted subjects.
        signup-attack-defender labels and archives floods in Gmail. Sublime and Proofpoint protect organizations.
        SignalKept reads supplied originals, keeps the exact evidence line and measures what it misses.</p>
      <p><a href="https://www.bacs.admin.ch/en/26w6-en">Swiss NCSC guidance</a></p>
    </section>
  )
}
