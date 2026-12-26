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

  const display = report?.final_test ?? report
  const live = report?.live_model_comparison
  const local = display?.modes.local
  return (
    <section className="detail-panel evidence" aria-labelledby="proof-title" data-demo="evaluation">
      <h1 id="proof-title">How well it works</h1>
      <p>We compare the reader with the Swiss NCSC’s advice to search for
        “password,” “payment,” “order,” or “security.”</p>
      {error && <p role="alert" className="form-error">{error}</p>}
      {!report && !error && <p role="status">Loading measured results…</p>}
      {display && (
        <>
          <p className="sample">Synthetic {display.split === 'dev' ? 'development' : 'frozen test'} set.
            {' '}{display.floods.toLocaleString()} floods and {display.messages.toLocaleString()} emails.</p>
          <div className="table-scroll" tabIndex={0} role="region" aria-label="Benchmark comparison">
            <table>
              <caption>Alerts surfaced, with 95% confidence intervals</caption>
              <thead><tr><th scope="col">Method</th><th scope="col">Buried alerts</th>
                <th scope="col">95% interval</th>
              </tr></thead>
              <tbody>{modes.map(([key, name]) => {
                const mode = display.modes[key]
                return mode?.alerts && (
                  <tr key={key}>
                    <th scope="row">{name}</th>
                    <td>{mode.alerts.found} of {mode.alerts.total}</td>
                    <td>{interval(mode.alerts)}</td>
                  </tr>
                )
              })}</tbody>
            </table>
          </div>
          {live && (
            <div className="table-scroll" tabIndex={0} role="region" aria-label="Live Gemini comparison">
              <table>
                <caption>Live Gemini comparison on the synthetic development set
                  ({live.floods} floods, {live.messages} emails)</caption>
                <thead><tr><th scope="col">Method</th><th scope="col">Buried alerts</th>
                  <th scope="col">Gemini calls</th></tr></thead>
                <tbody>{modes.map(([key, name]) => {
                  const mode = live.modes[key]
                  return mode?.alerts && (
                    <tr key={key}><th scope="row">{name}</th>
                      <td>{mode.alerts.found} of {mode.alerts.total}</td>
                      <td>{mode.model_calls ?? 0}</td>
                    </tr>
                  )
                })}</tbody>
              </table>
            </div>
          )}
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
                  const mode = display.modes[key]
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
          {report?.greeting_sensitivity && (
            <details className="breakdown">
              <summary>Does a generic greeting sway the classifier?</summary>
              <p>We repeated the synthetic development checks after removing the generic opening
                greeting. We also measured whether the greeting alone would be kept.</p>
              <dl className="results-list">
                {[
                  ['original', 'Original alert'],
                  ['greeting_removed', 'Greeting removed'],
                  ['greeting_only', 'Greeting alone'],
                ].map(([key, label]) => {
                  const rate = key ? report.greeting_sensitivity?.[key] : undefined
                  return rate && <div key={key}><dt>{label}</dt><dd>{rate.found} of {rate.total}</dd></div>
                })}
              </dl>
            </details>
          )}
          {report?.out_of_distribution && (
            <details className="breakdown">
              <summary>Check on unrelated public mail</summary>
              <p>In the SpamAssassin hard-ham corpus, SignalKept kept
                {' '}{report.out_of_distribution.local_kept.found} of {report.out_of_distribution.mails_read}.
                The keyword search kept {report.out_of_distribution.swiss_kept.found}.
                The corpus does not label account alerts.</p>
            </details>
          )}
          {report?.first_pass_performance && (
            <details className="breakdown">
              <summary>Local timing</summary>
              <p>The first pass on {report.first_pass_performance.messages_per_trial.toLocaleString()} synthetic
                emails took a median of {Math.round(report.first_pass_performance.median_ms.median ?? 0)} ms
                {' '}on the {report.first_pass_performance.cpu}
                {' '}across {report.first_pass_performance.median_ms.n} runs.</p>
              {report.browser_performance && <dl className="results-list">
                {Object.entries(report.browser_performance.viewports).map(([key, run]) => (
                  <div key={key}><dt>{key === 'desktop' ? 'Desktop Chrome' : '360 px emulation'}</dt>
                    <dd>{run.median_ms} ms median, {run.worst_ms} ms worst ({run.n} runs)</dd></div>
                ))}
              </dl>}
            </details>
          )}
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
